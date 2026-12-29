"""动物级表格和自包含中文SVG图；不需网络、字体下载或外部脚本。"""

import csv
import html


def label(text):
    return html.escape(str(text), quote=True)


def fmt(v, digits=2, rate=False):
    if v is None:
        return "未定义"
    return f"{float(v) * (100 if rate else 1):.{digits}f}"


def save_table(path, cols, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for row in rows:
            # 防止用户定义的分组/编号被表格软件解释为公式；数值列保持原值。
            w.writerow(
                [
                    "'" + s
                    if isinstance(s, str) and s.lstrip().startswith(("=", "+", "@", "-"))
                    else s
                    for s in row
                ]
            )


def produce_tables(dst, fields, animals, tests):
    def pct(v):
        return "" if v is None else round(100 * float(v), 8)

    def dec(v):
        return "" if v is None else float(v)

    fcols = [
        "视野编号",
        "动物编号",
        "组别",
        "计量模式",
        "实例数",
        "初始近界阳性",
        "初始全部阳性",
        "复核后近界阳性",
        "复核后全部阳性",
        "已判细胞数",
        "改变判读数",
        "最终存疑数",
        "边界有改动",
        "边界阶段秒",
        "点审阶段秒",
    ]
    fkeys = [
        "case",
        "animal",
        "group",
        "mode",
        "n_cells",
        "before_num",
        "before_den",
        "after_num",
        "after_den",
        "reviewed",
        "changed",
        "uncertain",
        "geometry_changed",
        "stage1",
        "stage2",
    ]
    save_table(
        dst / "视野核算.csv",
        fcols,
        (
            [
                f[k] if k != "mode" else ("物理标尺" if f[k] == "physical" else "像素演示")
                for k in fkeys
            ]
            for f in fields
        ),
    )
    acols = [
        "动物编号",
        "组别",
        "口径",
        "视野数",
        "初始有效视野",
        "最终有效视野",
        "初始近界阳性合计",
        "初始全部阳性合计",
        "最终近界阳性合计",
        "最终全部阳性合计",
        "初始比例百分数",
        "最终比例百分数",
        "变化百分点",
        "双阶段均有效视野数",
        "同一有效视野均值变化百分点",
        "已判细胞数",
        "改变判读数",
        "最终存疑数",
        "边界改动视野数",
        "边界阶段秒",
        "点审阶段秒",
        "合计秒",
    ]
    save_table(
        dst / "独立动物双口径.csv",
        acols,
        (
            [
                a[k]
                for k in (
                    "animal",
                    "group",
                    "endpoint",
                    "n_fov",
                    "before_valid",
                    "after_valid",
                    "before_num",
                    "before_den",
                    "after_num",
                    "after_den",
                )
            ]
            + [pct(a[k]) for k in ("before", "after", "delta")]
            + [a["paired_fov"], pct(a["paired_mean_delta"])]
            + [
                a[k]
                for k in (
                    "reviewed",
                    "changed",
                    "uncertain",
                    "geometry_changed",
                    "stage1",
                    "stage2",
                )
            ]
            + [a["stage1"] + a["stage2"]]
            for a in animals
        ),
    )
    labels = {"before": "复核前", "after": "复核后", "delta": "前后变化"}
    cols = [
        "口径",
        "比较阶段",
        "第一组",
        "第二组",
        "第一组有效动物数",
        "第二组有效动物数",
        "两组均值差百分点",
        "第一组U值",
        "双侧秩和检验p",
        "双侧精确置换p",
        "同等或更极端排列数",
        "全部标签排列数",
    ]
    save_table(
        dst / "动物间统计检验.csv",
        cols,
        (
            [
                t["endpoint"],
                labels[t["stage"]],
                t["group_a"],
                t["group_b"],
                t["n_a"],
                t["n_b"],
                pct(t["effect"]),
                dec(t["u"]),
                dec(t["mw_p"]),
                dec(t["exact_p"]),
                t["extreme"],
                t["permutations"],
            ]
            for t in tests
        ),
    )


def chart(rows):
    animals = [r for r in rows if r["endpoint"] == "细胞池化"]
    h = 120 + len(animals) * 35
    w = 920
    s = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="各动物复核前后比例，初始与最终配对"><rect width="100%" height="100%" fill="white"/>',
        '<g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="#233343">',
        '<text x="26" y="29" font-size="18">每只动物复核前后，近界阳性占全部阳性的比例</text>',
        '<text x="26" y="52" font-size="13">空心为复核前，实心为复核后。两栏采用不同视野汇总口径。</text>',
    ]
    for col, ep in enumerate(["细胞池化", "视野等权"]):
        x = 205 + col * 355
        s.append(f'<text x="{x}" y="77" font-size="14">{ep}</text>')
        for mark in (0, 50, 100):
            xx = x + 2.95 * mark
            s.append(
                f'<line x1="{xx}" x2="{xx}" y1="88" y2="{h - 21}" stroke="#dce3e8"/><text x="{xx}" y="{h - 5}" font-size="11" text-anchor="middle">{mark}%</text>'
            )
        rr = [r for r in rows if r["endpoint"] == ep]
        for i, r in enumerate(rr):
            y = 104 + i * 35
            if col == 0:
                name = label(r["animal"] + " · " + r["group"])
                s.append(
                    f'<text x="16" y="{y + 4}" font-size="13"><title>{name}</title>{name[:38]}</text>'
                    if len(name) < 35
                    else f'<text x="16" y="{y + 4}" font-size="12"><title>{name}</title>{label((r["animal"] + " · " + r["group"])[:13])}…</text>'
                )
            prior, after = r["before"], r["after"]
            if prior is not None and after is not None:
                s.append(
                    f'<line x1="{x + 295 * float(prior)}" x2="{x + 295 * float(after)}" y1="{y}" y2="{y}" stroke="#669395" stroke-width="3"/>'
                )
            for val, color, rad in ((prior, "white", 6), (after, "#18786b", 3.8)):
                if val is not None:
                    s.append(
                        f'<circle cx="{x + 295 * float(val):.3f}" cy="{y}" r="{rad}" stroke="#18786b" fill="{color}"/>'
                    )
    return "".join(s) + "</g></svg>"


def render(dst, rows, tests, mode, skipped, simulated):
    unit = "20 µm" if mode == "physical" else "20 px（像素演示）"
    title = ("模拟验收 · " if simulated else "") + "独立动物复核总结单"
    sub = (
        "本页使用模拟复核操作，仅检验软件；计时不代表人工阅片工时。"
        if simulated
        else "计时取自各视野已完成归档的两个活动阶段，均扣除暂停。"
    )
    desc = f"读数为距编辑边界两侧 {unit} 内的 CD8 阳性细胞数除以视野内全部 CD8 阳性细胞数。细胞池化先加分子分母，视野等权先算各有效视野率。没有阳性细胞的视野留空；有效视野数随复核变化时，另见 CSV 的配对视野变化。"
    inference = "每只动物在每项检验中仅贡献一个值。秩和检验用双侧渐近法，含并列及连续性校正；精确检验在保持两组动物数的所有组标签分配下，计算均值绝对差不少于观测值的比例。组间结果按独立、可交换动物解释；多组及多终点的 p 值未经多重校正。"
    names = len({r["animal"] for r in rows})
    sample = f"覆盖 {names} 只动物、{sum(r['n_fov'] for r in rows if r['endpoint'] == '细胞池化')} 个已归档视野。跳过 {skipped} 个非工作台归档 JSON。"
    ah = ["动物", "组别", "口径", "视野数", "初始 %", "最终 %", "变化 pp", "边界秒", "点审秒"]
    av = [
        [
            r["animal"],
            r["group"],
            r["endpoint"],
            r["n_fov"],
            fmt(r["before"], rate=True),
            fmt(r["after"], rate=True),
            fmt(r["delta"], rate=True),
            fmt(r["stage1"]),
            fmt(r["stage2"]),
        ]
        for r in rows
    ]
    th = [
        "口径",
        "阶段",
        "第一组−第二组",
        "有效动物数",
        "均差 pp",
        "U",
        "秩和 p",
        "置换 p",
        "极端/全部",
    ]
    stage = {"before": "复核前", "after": "复核后", "delta": "前后变化"}
    tv = [
        [
            t["endpoint"],
            stage[t["stage"]],
            t["group_a"] + " − " + t["group_b"],
            str(t["n_a"]) + "/" + str(t["n_b"]),
            fmt(t["effect"], rate=True),
            fmt(t["u"], 1),
            fmt(t["mw_p"], 6),
            fmt(t["exact_p"], 6),
            str(t["extreme"]) + "/" + str(t["permutations"]),
        ]
        for t in tests
    ]

    def table_html(header, body):
        return (
            "<table><tr>"
            + "".join("<th>" + label(s) + "</th>" for s in header)
            + "</tr>"
            + "".join(
                "<tr>" + "".join("<td>" + label(s) + "</td>" for s in row) + "</tr>" for row in body
            )
            + "</table>"
        )

    def table_md(header, body):
        def clean(s):
            return label(s).replace("|", "\\|").replace("[", "\\[").replace("]", "\\]")

        line = lambda row: "| " + " | ".join(clean(s) for s in row) + " |"
        return "\n".join([line(header), line(["---"] * len(header)), *[line(r) for r in body]])

    svg = chart(rows)
    (dst / "动物双口径对比.svg").write_text(svg, encoding="utf-8")
    note = "" if tests else "仅有一个组，未作组间检验。"
    css = "body{font:16px/1.55 'Microsoft YaHei',sans-serif;color:#233343;max-width:1080px;margin:auto;padding:32px}svg{width:100%;height:auto}table{border-collapse:collapse;width:100%;font-size:14px}th,td{padding:6px;text-align:left;border-bottom:1px solid #ccd5df}th{background:#edf4f2}h1,h2{color:#185e58}"
    page = f'<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>{title}</title><style>{css}</style><h1>{title}</h1><p>{sub}</p><p>{sample}</p><p>{desc}</p>{svg}{table_html(ah, av)}<h2>独立动物组间比较</h2><p>{inference}</p><p>{note}</p>{table_html(th, tv)}</html>'
    (dst / "动物复核总结单.html").write_text(page, encoding="utf-8")
    (dst / "动物复核总结单.md").write_text(
        f"# {title}\n\n{sub}\n\n{sample}\n\n{desc}\n\n![各动物复核前后读数](动物双口径对比.svg)\n\n{table_md(ah, av)}\n\n## 独立动物组间比较\n\n{inference}\n\n{note}\n\n{table_md(th, tv)}\n",
        encoding="utf-8",
    )
