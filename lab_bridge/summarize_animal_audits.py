"""批量读取工作台存档与动物分组，在独立动物层面汇总两阶段结果。"""

import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from lab_bridge.core_animal_audit import aggregate, compare
from lab_bridge.utils_animal_io import load_fields, read_map
from lab_bridge.utils_animal_plot import produce_tables, render


def summarize(folder, map_path, output, simulated=False):
    folder, map_path, output = (Path(x).resolve() for x in (folder, map_path, output))
    if not folder.is_dir():
        raise ValueError("找不到存档目录")
    fields, skipped = load_fields(folder, read_map(map_path))
    modes = {f["mode"] for f in fields}
    if len(modes) != 1:
        raise ValueError("物理标尺与像素演示不能混合汇总，请分批并分别提供映射表")
    rows = aggregate(fields)
    tests = compare(rows)
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output, prefix=".animal-") as tmp:
        stage = Path(tmp)
        produce_tables(stage, fields, rows, tests)
        render(stage, rows, tests, modes.pop(), skipped, simulated)
        for src in stage.iterdir():
            os.replace(src, output / src.name)
    return len(fields), len(rows) // 2


def main(argv=None):
    ap = argparse.ArgumentParser(prog="lab-bridge summarize", description=__doc__)
    ap.add_argument(
        "--audits",
        "--audit-dir",
        required=True,
        type=Path,
        help="已完成的工作台JSON存档目录，可含子目录",
    )
    ap.add_argument(
        "--animal-group-map",
        "--map",
        required=True,
        type=Path,
        help="CSV列 case_id,animal_id,group 或对应中文列",
    )
    ap.add_argument("--output-dir", "--out", required=True, type=Path)
    ap.add_argument("--simulated", action="store_true", help="将模拟验收标注在报告中")
    args = ap.parse_args(argv)
    try:
        n, a = summarize(args.audits, args.animal_group_map, args.output_dir, args.simulated)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        ap.exit(2, "动物汇总失败：" + str(exc) + "\n")
    print(f"已完成 {n} 个视野、{a} 只独立动物的双口径汇总。")


if __name__ == "__main__":
    main()
