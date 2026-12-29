"""将一个视野的原始通道、合法边界和全量细胞打包为离线复核页。"""

import argparse
import base64
import csv
import gzip
import hashlib
import html
import io
import json
import math
import os
import re
import tempfile
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

from lab_bridge.core_geometry import simple_polygon as _simple

ROLES = ("panck", "cd8", "dapi")
TEMPLATE = Path(__file__).resolve().with_name("studio_template.tpl")


def _short_text(value):
    """公开字段不能携带机器绝对路径、内网路径或换行。"""
    text = str(value).strip()
    is_path = re.search(r"(?:\b[a-z]:[\\/]|\\\\|file://)", text, re.I) or text.startswith("/")
    if is_path or any(ord(c) < 32 for c in text):
        raise ValueError("样本代号和标尺来源只能含公开短文本")
    return text


def _plane(values):
    a = np.asarray(values)
    if a.ndim != 2 or 0 in a.shape or a.dtype.kind not in "uifb" or not np.isfinite(a).all():
        raise ValueError("荧光通道须为非空二维有限数值平面")
    if a.dtype.kind in "ub" and a.dtype.itemsize <= 2:
        dtype, word = "<u2", "u16"
    elif a.dtype.kind == "f" and a.dtype.itemsize <= 4:
        dtype, word = "<f4", "f32"
    else:
        dtype, word = "<f8", "f64"
        if a.dtype.kind in "iu" and (a.min() < -(2**53) or a.max() > 2**53):
            raise ValueError("大整数超出浏览器可精确表示的范围")
    raw = np.ascontiguousarray(a, dtype=dtype).tobytes()
    return dict(
        width=a.shape[1],
        height=a.shape[0],
        original_dtype=str(a.dtype),
        format=word,
        sha256=hashlib.sha256(raw).hexdigest(),
        data=base64.b64encode(zlib.compress(raw, 5)).decode("ascii"),
    )


def _short_cells(rows, width, height):
    result, seen = [], set()
    for c in rows:
        raw_id = c["id"]
        if raw_id is None:
            raise ValueError("细胞编号缺失")
        uid = _short_text(raw_id)
        x, y, initial = float(c["x"]), float(c["y"]), float(c["initial"])
        if (
            not uid
            or uid in seen
            or not (0 <= x < width and 0 <= y < height)
            or initial not in (0, 1, 2)
        ):
            raise ValueError("细胞 ID 重复、坐标出界或判读无效")
        seen.add(uid)
        score = None if c.get("score") is None else float(c["score"])
        if score is not None and not math.isfinite(score):
            raise ValueError("连续分数必须是有限值")
        result.append(dict(id=uid, x=x, y=y, initial=int(initial), score=score))
    return result


def _he_layer(data, shape):
    if data is None:
        return None
    im = Image.fromarray(np.asarray(data))
    if im.size != (shape[1], shape[0]) or im.mode not in ("L", "RGB", "RGBA"):
        raise ValueError("同片明场必须已经与通道配准，且为8位灰度或RGB图像")
    f = io.BytesIO()
    im.save(f, format="PNG")
    raw = f.getvalue()
    return dict(
        data=base64.b64encode(raw).decode("ascii"),
        bytes=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
    )


def pack_review(
    output_path,
    *,
    channels,
    cells,
    polygon,
    case_id,
    pixel_size_um=None,
    he=None,
    scale_source="用户指定",
    pixel_warning="",
):
    if set(channels) != set(ROLES):
        raise ValueError("需要三个指定荧光通道")
    shape = np.shape(channels["panck"])
    if len(shape) != 2 or any(np.shape(channels[k]) != shape for k in ROLES):
        raise ValueError("各通道尺寸须一致")
    px = None if pixel_size_um is None else float(pixel_size_um)
    if px is not None and (not math.isfinite(px) or px <= 0):
        raise ValueError("物理模式的 µm/px 必须为有限正数")
    sample = _short_text(case_id)
    if not sample:
        raise ValueError("样本代号不能为空")
    source = _short_text(scale_source or "用户指定")
    if px is None:
        note = _short_text(pixel_warning or "当前仅作像素级联调演示，不报微米读数")
        title = sample + " · " + note
        note += "。近界队列使用 20 px。"
    else:
        title = sample + " · 局部复核工作台"
        note = f"标尺 {px:g} µm/px，来源：{source}。近界队列使用 20 µm。"
    points = [[float(x), float(y)] for x, y in polygon]
    if any(not (0 <= x < shape[1] and 0 <= y < shape[0]) for x, y in points):
        raise ValueError("边界超出图框")
    if points and not _simple(points):
        raise ValueError("边界自交、重复或退化")
    payload = dict(
        case_id=sample,
        channels={k: _plane(channels[k]) for k in ROLES},
        cells=_short_cells(cells, shape[1], shape[0]),
        polygon=points,
        he=_he_layer(he, shape),
        pixel_size_um=px,
        scale_source=source,
        note=note,
    )
    blob = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    blob = blob.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    replacements = {"TITLE": html.escape(title), "NOTE": html.escape(note), "JSON": blob}
    page = re.sub(
        r"@@BRIDGE_(TITLE|NOTE|JSON)@@",
        lambda match: replacements[match[1]],
        TEMPLATE.read_text(encoding="utf-8-sig"),
    )
    dest = Path(output_path).resolve()
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=dest.parent, suffix=".tmp", mode="w", encoding="utf-8", newline="\n", delete=False
        ) as f:
            tmp = Path(f.name)
            f.write(page)
        os.replace(tmp, dest)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
    return dest


def pack_kit(kit, output=None):
    kit = Path(kit).resolve()
    manifest = json.loads((kit / "kit_manifest.json").read_text(encoding="utf-8-sig"))

    def member(name):
        p = (kit / name).resolve()
        if not p.is_relative_to(kit):
            raise ValueError("套件成员越出所在文件夹")
        return p

    def read_image(name):
        with Image.open(member(name)) as im:
            return np.array(im)

    full = manifest.get("cells_full")
    if full:
        with gzip.open(member(full), "rt", encoding="utf-8-sig") as f:
            cells = json.load(f)
    else:
        calls = {"阴性": 0, "阳性": 1, "存疑": 2, "0": 0, "1": 1, "2": 2}
        with member(manifest["cells"]).open(encoding="utf-8-sig", newline="") as f:
            cells = [
                dict(
                    id=c["细胞编号"],
                    x=c["质心横坐标像素"],
                    y=c["质心纵坐标像素"],
                    initial=calls[c["CD8初判"]],
                    score=c["CD8扣背景分数"],
                )
                for c in csv.DictReader(f)
            ]
    poly = json.loads(member(manifest["polygon"]).read_text(encoding="utf-8-sig"))
    return pack_review(
        output or kit / "review_studio.html",
        channels={k: read_image(manifest["channels"][k]) for k in ROLES},
        cells=cells,
        polygon=poly["vertices"] if isinstance(poly, dict) else poly,
        case_id=manifest["case_id"],
        pixel_size_um=manifest["pixel_size_um"],
        he=read_image(manifest["he"]) if manifest.get("he") else None,
        scale_source=manifest.get("scale_source", "用户指定"),
        pixel_warning=manifest.get("pixel_warning", ""),
    )


def main(argv=None):
    cli = argparse.ArgumentParser(
        prog="lab-bridge pack",
        description="将自动准备工具生成的标准视野包制成可直接双击的离线复核工作台",
    )
    cli.add_argument("--kit", required=True, type=Path, help="含 kit_manifest.json 的视野目录")
    cli.add_argument("--output", type=Path, help="默认生成视野目录内的 review_studio.html")
    a = cli.parse_args(argv)
    try:
        print(pack_kit(a.kit, a.output))
    except (KeyError, ValueError, OSError, TypeError) as exc:
        cli.exit(2, f"打包失败：{exc}\n")


if __name__ == "__main__":
    main()
