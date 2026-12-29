"""读取工作台已完成 JSON、动物映射表；逐细胞复核读数与导出值核对。"""

import csv
import json
import math


def number(value, what, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(what + " 必须为有限数值")
    if value < 0 or (positive and value <= 0):
        raise ValueError(what + " 范围无效")
    return float(value)


def identifier(value):
    if not isinstance(value, str) or not value.strip() or any(c in value for c in "\r\n\0/\\"):
        raise ValueError("视野、动物及组别须使用非空代号")
    return value.strip()


def read_map(path):
    keys = {"case_id": "视野编号", "animal_id": "动物编号", "group": "组别"}
    out = {}
    owners = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        dr = csv.DictReader(f)
        if not dr.fieldnames:
            raise ValueError("映射表为空")
        cols = {k: k if k in dr.fieldnames else v for k, v in keys.items()}
        if not set(cols.values()) <= set(dr.fieldnames):
            raise ValueError("映射表需要 case_id,animal_id,group 或对应中文列")
        for row in dr:
            field, animal, group = (identifier(row[cols[k]]) for k in keys)
            if field in out:
                raise ValueError("重复视野映射：" + field)
            if animal in owners and owners[animal] != group:
                raise ValueError("一个动物出现两个组：" + animal)
            out[field] = (animal, group)
            owners[animal] = group
    if not out:
        raise ValueError("映射表没有数据")
    return out


def extract(a):
    if type(a.get("schema_version")) is not int or a.get("schema_version") not in (1, 2):
        raise ValueError("无法识别的审计版本")
    if not a.get("finished_at"):
        raise ValueError("需要完成两阶段后的归档")
    mode = a.get("measurement_mode", "physical")
    if mode not in ("physical", "pixel_only"):
        raise ValueError("未知计量模式：" + str(mode))
    if mode == "physical":
        scale = a["scale"]
        for key in ("x_um_per_px", "y_um_per_px"):
            number(scale.get(key), key, True)
    unit = "px" if mode == "pixel_only" else "um"
    radius = number(a["queue"].get("radius_" + unit), "近界半径", True)
    if abs(radius - 20) > 1e-9:
        raise ValueError("当前工作台口径要求20单位半径")
    rows = a["cells"]
    ids = set()
    if not isinstance(a["queue"]["ids"], list):
        raise ValueError("近界队列格式无效")
    queue = {str(i) for i in a["queue"]["ids"]}
    if not isinstance(rows, list) or not rows:
        raise ValueError("缺少逐细胞表")
    out = dict(
        case=identifier(a["case_id"]),
        mode=mode,
        n_cells=len(rows),
        reviewed=0,
        changed=0,
        uncertain=0,
    )
    for stage, key in [("before", "initial"), ("after", "final")]:
        num = den = unc = 0
        for c in rows:
            label = c[key]
            cell_id = str(c["id"])
            if label not in (0, 1, 2) or isinstance(label, bool):
                raise ValueError("判读编码应为0、1或2")
            dist = number(c["distance_" + stage + "_" + unit], "边界距离")
            if stage == "after":
                if c["id"] is None or not cell_id.strip() or cell_id in ids:
                    raise ValueError("实例编号空或重复")
                ids.add(cell_id)
                out["reviewed"] += int(c.get("reviewed") is True)
                out["changed"] += int(c["initial"] != label)
                if (cell_id in queue) != (dist <= radius + 1e-9):
                    raise ValueError("队列与编辑后边界距离不符")
                if cell_id in queue and c.get("reviewed") is not True:
                    raise ValueError("队列有未完成判读")
                if cell_id not in queue and (c.get("reviewed") is True or c["initial"] != label):
                    raise ValueError("队列外的点不应被复核或改变判读")
            den += label == 1
            num += label == 1 and dist <= radius + 1e-9
            unc += label == 2
        tally = a["readouts"][stage]
        if (num, den, unc) != (tally["near_positive"], tally["positive_total"], tally["uncertain"]):
            raise ValueError("逐细胞计数与存档汇总不符")
        archived = tally.get("rate_pct")
        if (
            den
            and (
                archived is None or not math.isclose(float(archived), 100 * num / den, abs_tol=1e-7)
            )
        ) or (not den and archived is not None):
            raise ValueError("存档比率与计数不符")
        out[stage + "_num"], out[stage + "_den"] = num, den
    if not queue <= ids or len(queue) != len(a["queue"]["ids"]):
        raise ValueError("归档队列含未知或重复实例")
    out["uncertain"] = unc
    g = a["geometry"]
    out["geometry_changed"] = int(g["before"] != g["after"])
    tm = a["timings"]
    if tm.get("paused_time_excluded") is not True:
        raise ValueError("计时未注明扣除暂停")
    out["stage1"] = number(tm["stage1_seconds"], "边界阶段秒数")
    out["stage2"] = number(tm["stage2_seconds"], "点审阶段秒数")
    return out


def load_fields(folder, mapping):
    seen = {}
    skipped = []
    images = {}
    for p in sorted(folder.rglob("*.json")):
        a = json.loads(p.read_text(encoding="utf-8-sig"))
        if not isinstance(a, dict) or not ({"schema_version", "case_id", "cells"} <= a.keys()):
            skipped.append(p.name)
            continue
        f = extract(a)
        k = f["case"]
        if k not in mapping:
            raise ValueError("有归档但遗漏视野映射：" + k)
        if k in seen:
            raise ValueError("同一视野被归档多次，需选定一次复核：" + k)
        sources = a.get("sources") or {}
        hashes = tuple((sources.get(role) or {}).get("sha256") for role in ("panck", "cd8", "dapi"))
        if all(hashes):
            if hashes in images:
                raise ValueError("同一套通道像素被多个存档重复使用：" + k + "、" + images[hashes])
            images[hashes] = k
        f["animal"], f["group"] = mapping[k]
        seen[k] = f
    if set(mapping) != set(seen):
        raise ValueError("缺归档：" + ", ".join(sorted(set(mapping) - set(seen))))
    return list(seen.values()), len(skipped)
