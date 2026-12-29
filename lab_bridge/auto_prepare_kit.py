"""把一幅配准视野变成可复核的候选点、上皮候选边界和离线工作台。"""

import argparse
import os
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

from lab_bridge.core_cells import SHA_CYTO3, score_cells, segment
from lab_bridge.core_geometry import boundary_distances, nests_from_ck
from lab_bridge.utils_io_plot import read_plane, save_cells, save_json, write_images

ROLES = ("panck", "cd8", "dapi")


def parser():
    p = argparse.ArgumentParser(prog="lab-bridge prepare", description=__doc__)
    p.add_argument(
        "--input-dir", type=Path, help="ImageJ 导出的目录，包含 panck.tif、cd8.tif、dapi.tif"
    )
    for role in ROLES:
        p.add_argument("--" + role, type=Path, help="独立单通道强度TIFF/PNG")
        p.add_argument("--" + role + "-index", type=int, help="从零起的TIFF通道索引")
    p.add_argument("--ome", type=Path, help="含三个标记的多页TIFF/OME-TIFF")
    p.add_argument("--z-index", type=int, help="Z 轴索引，从 0 开始")
    p.add_argument("--t-index", type=int, help="时间轴索引，从 0 开始")
    p.add_argument("--he", type=Path, help="已配准、同宽高H&E，可选")
    scale = p.add_mutually_exclusive_group(required=True)
    scale.add_argument("--pixel-size-um", type=float, help="正数，单位微米/像素，等方像素")
    scale.add_argument("--pixel-only-mode", action="store_true", help="仅保留像素读数")
    p.add_argument("--pixel-warning", default=None, help="像素模式的额外说明")
    p.add_argument("--scale-source", default="操作者指定", help="标尺来源的简短记录")
    p.add_argument("--output-dir", "--out", type=Path, required=True, help="新建或空的输出目录")
    p.add_argument("--field-id", default="视野", help="脱敏的唯一视野代号，汇总时与映射表对应")
    p.add_argument(
        "--pack-html", action="store_true", help="同时生成可离线打开的 review_studio.html"
    )
    p.add_argument(
        "--fast-watershed",
        action="store_true",
        help="使用无需模型的 DAPI 分水岭，省略时需要本地 cyto3",
    )
    p.add_argument(
        "--weights",
        type=Path,
        default=Path("weights") / "cyto3",
        help="本地 cyto3 权重，默认从当前目录 weights/cyto3 读取",
    )
    p.add_argument("--diameter-px", type=float, default=20.0, help="估计的实例直径，默认 20 px")
    p.add_argument(
        "--min-nest-area-px", type=int, default=24, help="保留 PanCK 区域的最小像素数，默认 24"
    )
    p.add_argument(
        "--device", choices=["auto", "cpu", "cuda"], default="auto", help="cyto3 计算设备"
    )
    return p


def inputs(args):
    from lab_bridge.pack_review_html import _short_text

    args.field_id = args.field_id.strip()
    args.scale_source = args.scale_source.strip() or "操作者指定"
    for text in (args.field_id, args.scale_source, args.pixel_warning or ""):
        _short_text(text)
        if "\\" in text:
            raise ValueError("视野标识、尺度来源和提示中请勿包含本机文件路径")
    if not args.field_id or len(args.field_id) > 120 or "/" in args.field_id:
        raise ValueError("视野编号须为 1–120 个字符且不含斜杠")
    if args.pixel_size_um is not None and not (
        np.isfinite(args.pixel_size_um) and args.pixel_size_um > 0
    ):
        raise ValueError("像素尺度必须是正有限数")
    if not np.isfinite(args.diameter_px) or args.diameter_px <= 0 or args.min_nest_area_px < 1:
        raise ValueError("实例直径和最小巢面积应为正值")
    if args.input_dir:
        if (
            args.ome
            or any(getattr(args, n) or getattr(args, n + "_index") is not None for n in ROLES)
            or args.t_index is not None
            or args.z_index is not None
        ):
            raise ValueError("使用 --input-dir 时不能同时指定其他荧光图或索引")
        planes = {n: args.input_dir / (n + ".tif") for n in ROLES}
    else:
        planes = {n: args.ome or getattr(args, n) for n in ROLES}
    if args.ome:
        if any(getattr(args, n) is not None for n in ROLES):
            raise ValueError("请在独立通道和同一OME两种方式中选一种")
        idx = [getattr(args, n + "_index") for n in ROLES]
        if None in idx or len(set(idx)) != 3:
            raise ValueError("OME三个通道均须提供不同的零基索引")
    elif not args.input_dir and any(getattr(args, n) is None for n in ROLES):
        raise ValueError("须提供PanCK、CD8、DAPI三个独立通道")
    # A repeated file is only a distinct plane when it has a distinct channel index.
    selected = {(path.resolve(), getattr(args, n + "_index") or 0) for n, path in planes.items()}
    if len(selected) != 3:
        raise ValueError("三个荧光通道不能重复选择同一图像平面")
    channels = {
        n: read_plane(planes[n], getattr(args, n + "_index"), args.z_index, args.t_index)
        for n in ROLES
    }
    shape = channels["panck"].shape
    if any(a.shape != shape for a in channels.values()):
        raise ValueError("通道尺寸不一致，请先配准")
    he = None
    if args.he:
        with Image.open(args.he) as image:
            he = np.asarray(image.convert("RGB")).copy()
        if he.shape[:2] != shape:
            raise ValueError("H&E与荧光图尺寸不一致，请先配准")
    return channels, he


def bundle(stage, args, channels, he):
    scale = args.pixel_size_um
    mask = segment(channels, args.fast_watershed, args.weights, args.diameter_px, args.device)
    rows, cut, nbg = score_cells(mask, channels["cd8"])
    epithelial, nests, ckcut = nests_from_ck(channels["panck"], args.min_nest_area_px)
    poly = nests[0]["vertices"] if nests else []
    x = np.array([r["x"] for r in rows])
    y = np.array([r["y"] for r in rows])
    dist = boundary_distances(x, y, poly)
    for r, delta in zip(rows, dist):
        r["distance_px"] = float(delta) if np.isfinite(delta) else None
    near = (dist * scale <= 20 + 1e-9) if scale is not None and nests else None
    calls = np.array([r["initial"] for r in rows], bool)
    area = int(np.count_nonzero(epithelial))
    perimeter = nests[0]["perimeter_px"] if nests else None
    meta = dict(
        case_id=args.field_id,
        width=mask.shape[1],
        height=mask.shape[0],
        segmentation="fast-watershed" if args.fast_watershed else "Cellpose cyto3",
        weights_sha256=None if args.fast_watershed else SHA_CYTO3,
        diameter_px=args.diameter_px,
        n_cells=len(rows),
        cd8_positive_n=int(calls.sum()),
        cd8_cut=cut,
        ring_background_fallback_n=nbg,
        ck_otsu_normalized=ckcut,
        n_nests=len(nests),
        epithelial_pixels=area,
        apparent_epithelial_fraction=area / mask.size,
        main_nest_fraction_of_epithelium=nests[0]["area_px"] / area if area else None,
        perimeter_px=perimeter,
        perimeter_um=None if scale is None or perimeter is None else perimeter * scale,
        near_n=None if near is None else int(near.sum()),
        near_cd8_positive_n=None if near is None else int((near & calls).sum()),
        near_cd8_fraction=float(calls[near].mean()) if near is not None and near.any() else None,
        pixel_size_um=scale,
        scale_status="pixel_only" if scale is None else "user_supplied",
        scale_source=args.scale_source if scale is not None else "仅像素预览",
        channel_dtype={k: str(v.dtype) for k, v in channels.items()},
        boundary_status="自动CK候选边界" if nests else "未检出可描绘的CK阳性巢，需人工描绘",
        boundary_scope="主巢外轮廓；仅独立前景像素计入面积，内孔不构成工作台边界",
        initial_rule="逐视野环带扣背景CD8分数Otsu；常量保持阴性",
        background_method="距最近实例边缘2–5px无细胞像素中位数；不足用全图非细胞中位数或零",
    )
    write_images(stage, channels, he, mask, epithelial)
    save_cells(stage, rows, scale)
    save_json(stage / "polygon.json", {"vertices": poly, "status": meta["boundary_status"]})
    save_json(stage / "polygons_all_nests.json", {"nests": nests, "total_epithelial_pixels": area})
    warn = args.pixel_warning or ("当前仅作像素级预览，不报微米读数" if scale is None else "")
    manifest = dict(
        case_id=args.field_id,
        channels={n: f"channel_{n}.tif" for n in ROLES},
        he="channel_he.png" if he is not None else None,
        cells="cells.csv",
        cells_full="cells_full.json.gz",
        polygon="polygon.json",
        pixel_size_um=scale,
        scale_source=meta["scale_source"],
        pixel_warning=warn,
    )
    save_json(stage / "kit_meta.json", meta)
    save_json(stage / "kit_manifest.json", manifest)
    if args.pack_html:
        from lab_bridge.pack_review_html import pack_review

        pack_review(
            stage / "review_studio.html",
            channels=channels,
            cells=rows,
            polygon=poly,
            case_id=args.field_id,
            pixel_size_um=scale,
            he=he,
            scale_source=meta["scale_source"],
            pixel_warning=warn,
        )
    return meta


def prepare(args):
    channels, he = inputs(args)
    out = args.output_dir.resolve()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise ValueError("输出目录必须为空或尚不存在，避免覆盖既有实验")
    out.parent.mkdir(parents=True, exist_ok=True)
    if not args.fast_watershed:
        os.environ.setdefault("CELLPOSE_LOCAL_MODELS_PATH", str(args.weights.resolve().parent))
    with tempfile.TemporaryDirectory(prefix=".bridge-", dir=out.parent) as tmp:
        stage = Path(tmp) / "kit"
        stage.mkdir()
        meta = bundle(stage, args, channels, he)
        if out.exists():
            out.rmdir()
        stage.rename(out)
    return meta


def main(argv=None):
    p = parser()
    args = p.parse_args(argv)
    try:
        info = prepare(args)
    except (OSError, ValueError, ImportError) as e:
        p.exit(2, "准备失败：" + str(e) + "\n")
    print(
        f"实例 {info['n_cells']}，CK候选巢 {info['n_nests']}，主轮廓状态：{info['boundary_status']}"
    )
    if args.pack_html:
        print((args.output_dir / "review_studio.html").resolve())


if __name__ == "__main__":
    main()
