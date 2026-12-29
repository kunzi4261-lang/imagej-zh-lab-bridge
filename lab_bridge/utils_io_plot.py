"""图像读取以及仅保存可携带的相对文件名称、整洁中文表。"""

import csv
import gzip
import json
from pathlib import Path

import numpy as np
import tifffile
from PIL import Image


def scalar(image, role):
    a = np.asarray(image)
    if a.size == 0 or a.dtype.kind not in "uib":
        raise ValueError(role + "必须提供非空整数强度平面")
    if a.ndim == 3 and a.shape[-1] in (3, 4):
        if a.shape[-1] == 4 and np.any(
            a[..., 3] != (True if a.dtype.kind == "b" else np.iinfo(a.dtype).max)
        ):
            raise ValueError(role + "含透明度，不能确认原始单通道数值")
        rgb = a[..., :3]
        if np.array_equal(rgb[..., 0], rgb[..., 1]) and np.array_equal(rgb[..., 0], rgb[..., 2]):
            a = rgb[..., 0]
        else:
            active = [i for i in range(3) if np.any(rgb[..., i])]
            if len(active) != 1:
                raise ValueError(role + "是RGB合并图，请提供独立单通道")
            a = rgb[..., active[0]]
    if a.ndim != 2 or a.min() < 0 or a.max() > 65535:
        raise ValueError(role + "必须是二维、无符号强度范围0–65535的标量图")
    return np.asarray(a, dtype="u1" if a.dtype.itemsize <= 1 else "u2")


def read_plane(path, channel=None, z=None, t=None):
    path = Path(path)
    if path.suffix.lower() not in (".tiff", ".tif"):
        if path.suffix.lower() != ".png" or any(i is not None for i in (channel, z, t)):
            raise ValueError("独立输入支持TIFF/PNG，按索引取通道应使用多页TIFF")
        with Image.open(path) as img:
            if img.format != "PNG" or getattr(img, "is_animated", False):
                raise ValueError("请提供单帧 PNG 图像")
            if img.mode == "P":
                raise ValueError("调色板索引图没有独立通道强度")
            if "transparency" in img.info:
                raise ValueError("含透明度的 PNG 没有明确的单通道数值")
            if img.mode in ("RGB", "RGBA", "LA"):
                # Pillow exposes multi-sample 16-bit PNG data as 8-bit RGB(A).
                # Keep the native sample depth before checking for a single channel.
                import cv2

                pixels = cv2.imdecode(
                    np.frombuffer(path.read_bytes(), np.uint8), cv2.IMREAD_UNCHANGED
                )
                if pixels is None:
                    raise ValueError("无法解码 PNG 通道")
                return scalar(pixels, path.name)
            return scalar(np.asarray(img), path.name)
    with tifffile.TiffFile(path) as tf:
        series = tf.series[0]
        axes = series.axes
        for axis, index in (("Z", z), ("T", t)):
            # TIFF readers commonly omit singleton dimensions.
            if axis not in axes and index not in (None, 0):
                raise ValueError(f"TIFF没有请求的{axis}轴索引")
        if len(set(axes)) != len(axes) or not {"X", "Y"} <= set(axes):
            raise ValueError("无法确定TIFF空间轴")
        ax_c = "C" if "C" in axes else next((c for c in "QI" if c in axes), None)
        if channel is not None and ax_c is None:
            if channel != 0:
                raise ValueError("TIFF没有请求的通道索引")
        indices = []
        kept = []
        for axis, length in zip(axes, series.shape):
            if axis in "YXS":
                indices.append(slice(None))
                kept.append(axis)
                continue
            index = channel if axis == ax_c else z if axis == "Z" else t if axis == "T" else None
            if index is None and length != 1:
                raise ValueError(f"TIFF的{axis}轴长度{length}，请显式选择索引")
            i = 0 if index is None else index
            if not 0 <= i < length:
                raise ValueError(f"TIFF的{axis}轴索引{i}超界，范围0–{length - 1}")
            indices.append(i)
        # 对常规TCZYX平面只解码指定二维页，避免把大OME重复读入内存。
        tail = "".join(kept)
        if axes.endswith(tail) and len(series.pages) == int(
            np.prod(series.shape[: len(axes) - len(tail)], dtype=int)
        ):
            lead = indices[: len(axes) - len(tail)]
            page = int(np.ravel_multi_index(tuple(lead), series.shape[: len(lead)])) if lead else 0
            source = series.pages[page]
            if source is None:
                raise ValueError("TIFF 所选平面缺失")
            arr = source.asarray()
        else:
            arr = series.asarray()[tuple(indices)]
        want = [kept.index(k) for k in "YXS" if k in kept]
        return scalar(np.transpose(arr, want), path.name)


def save_json(path, obj):
    Path(path).write_text(
        json.dumps(obj, ensure_ascii=False, allow_nan=False, indent=2), encoding="utf-8"
    )


def save_cells(stage, rows, scale):
    keys = [
        "细胞编号",
        "质心横坐标像素",
        "质心纵坐标像素",
        "细胞面积像素",
        "CD8胞内均值",
        "CD8环带背景",
        "CD8扣背景分数",
        "CD8初判",
        "距主巢边界像素",
    ]
    if scale is not None:
        keys += ["距主巢边界微米", "近界20微米"]
    fmt = lambda x: "" if x is None else f"{x:.2f}"
    with (stage / "cells.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(keys)
        for r in rows:
            d = r["distance_px"]
            values = [
                r["id"],
                fmt(r["x"]),
                fmt(r["y"]),
                r["area_px"],
                fmt(r["raw_mean"]),
                fmt(r["ring_bg"]),
                fmt(r["score"]),
                "阳性" if r["initial"] else "阴性",
                fmt(d),
            ]
            if scale is not None:
                values.extend(
                    [
                        fmt(None if d is None else d * scale),
                        "" if d is None else ("是" if d * scale <= 20 + 1e-9 else "否"),
                    ]
                )
            w.writerow(values)
    with gzip.open(stage / "cells_full.json.gz", "wt", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def write_images(stage, channels, he, mask, epithelial):
    for key, im in channels.items():
        tifffile.imwrite(
            stage / f"channel_{key}.tif", im, photometric="minisblack", compression="zlib"
        )
    if he is not None:
        Image.fromarray(he).save(stage / "channel_he.png")
    tifffile.imwrite(
        stage / "cell_instances.tif",
        mask.astype("u2" if mask.max() <= 65535 else "u4"),
        compression="zlib",
    )
    Image.fromarray(epithelial).save(stage / "epithelium_mask.png")
