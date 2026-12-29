"""生成完全合成的三通道视野，方便无模型试用和回归测试。"""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import tifffile
from scipy.ndimage import gaussian_filter

from lab_bridge.auto_prepare_kit import parser, prepare


def synthetic_field(seed=42):
    """Deterministic geometric patterns, not a model of tissue or real measurements."""
    rng = np.random.default_rng(seed)
    h, w = 320, 544
    y, x = np.mgrid[:h, :w]
    x0, y0 = x - 254, y - 161
    theta = np.arctan2(y0, x0)
    radius = np.hypot(x0 / 159, y0 / 105)
    edge = 1 + 0.14 * np.cos(3 * theta) + 0.07 * np.sin(5 * theta)
    region = np.logical_or(radius < edge, ((x - 481) / 32) ** 2 + ((y - 96) / 45) ** 2 < 1)
    texture = 0.73 + 0.13 * np.sin(x / 13) * np.cos(y / 16) + 0.09 * np.cos((x + y) / 7)
    panck = gaussian_filter(region.astype(float), 2) * texture
    dapi = np.zeros_like(panck)
    cd8 = np.zeros_like(panck)
    for row, cy in enumerate(range(19, h - 12, 32)):
        for cx in range(18 + (row % 2) * 15, w - 14, 34):
            if rng.random() < 0.24:
                continue
            cx, cy_cell = np.array([cx, cy]) + rng.integers(-7, 8, 2)
            sl = np.s_[max(0, cy_cell - 16) : cy_cell + 17, max(0, cx - 16) : cx + 17]
            dx, dy = x[sl] - cx, y[sl] - cy_cell
            r = np.hypot(dx / rng.uniform(3.4, 5.3), dy / rng.uniform(3.6, 5.1))
            nucleus = np.exp(-0.5 * r**2)
            dapi[sl] += rng.uniform(0.55, 1) * nucleus
            panck[sl] *= 1 - 0.62 * nucleus
            level = rng.uniform(0.55, 1) if rng.random() < 0.35 else rng.uniform(0.01, 0.08)
            cd8[sl] += level * np.exp(-0.5 * ((r - 1.6) / 0.52) ** 2)
    return {
        name: np.clip(240 + plane * 53000, 0, 65535).astype("uint16")
        for name, plane in zip(("panck", "cd8", "dapi"), (panck, cd8, dapi))
    }


def make_demo(output, seed=42, field_id="DEMO-01"):
    output = Path(output).resolve()
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError("请指定空目录或新目录，以免覆盖已有文件")
    output.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=output.parent) as tmp:
        root = Path(tmp) / "demo"
        raw = root / "lab_bridge_input"
        raw.mkdir(parents=True)
        for role, image in synthetic_field(seed).items():
            tifffile.imwrite(raw / f"{role}.tif", image, photometric="minisblack", metadata=None)
        options = parser().parse_args(
            [
                "--input-dir",
                str(raw),
                "--pixel-size-um",
                "1",
                "--scale-source",
                "合成演示，非实验标尺",
                "--fast-watershed",
                "--pack-html",
                "--field-id",
                field_id,
                "--output-dir",
                str(root / "review"),
            ]
        )
        meta = prepare(options)
        if output.exists():
            output.rmdir()
        root.rename(output)
    return meta


def main(argv=None):
    cli = argparse.ArgumentParser(prog="lab-bridge demo", description=__doc__)
    cli.add_argument("--output-dir", type=Path, default=Path("demo"), help="默认生成到 demo/")
    cli.add_argument("--seed", type=int, default=42, help="合成图案随机种子")
    cli.add_argument("--field-id", default="DEMO-01")
    args = cli.parse_args(argv)
    try:
        meta = make_demo(args.output_dir, args.seed, args.field_id)
    except (OSError, ValueError) as exc:
        cli.exit(2, f"演示生成失败，{exc}\n")
    print(f"合成演示 · {meta['n_cells']} 个候选点，{meta['near_n']} 个近界点")
    print((args.output_dir / "review" / "review_studio.html").resolve())
