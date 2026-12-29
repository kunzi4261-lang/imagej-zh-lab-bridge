"""全视野分割和局部环带背景扣除。模型只接受已经SHA256核验的本地权重。"""

import hashlib
import os
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage as ndi

from lab_bridge.core_geometry import robust_unit

SHA_CYTO3 = "2dc3087a8abd7da46d1ab0ddd5824639933cc3ff63b382af3fa1939a392db93c"


def watershed(dapi, diameter):
    """DAPI水岭给出核种子，沿最近核外扩模拟胞体，不将结果当专家分割。"""
    a = ndi.gaussian_filter(robust_unit(dapi), 1.15)
    im = np.round(255 * a).astype("u1")
    _, fg = cv2.threshold(im, 0, 1, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    fg = ndi.binary_opening(fg).astype(bool)
    if not fg.any():
        return np.zeros(im.shape, "i4")
    distance = ndi.distance_transform_edt(fg)
    sz = max(3, int(round(diameter * 0.45)) | 1)
    peaks = (distance == ndi.maximum_filter(distance, size=sz)) & (distance >= 1.5)
    seed, _ = ndi.label(peaks)
    marks = np.ones(fg.shape, "i4")
    marks[fg] = 0
    marks[seed > 0] = seed[seed > 0] + 1
    cv2.watershed(cv2.cvtColor(255 - im, cv2.COLOR_GRAY2BGR), marks)
    nuclei = np.where((marks > 1) & fg, marks - 1, 0)
    if not nuclei.any():
        return np.zeros(im.shape, "i4")
    dst, ix = ndi.distance_transform_edt(nuclei == 0, return_indices=True)
    return np.where(dst <= max(1, diameter * 0.25), nuclei[tuple(ix)], 0).astype("i4")


@lru_cache(maxsize=3)
def load_model(weights, device):
    weights = Path(weights)
    if not weights.is_file():
        raise ValueError("找不到本地cyto3权重；请提供--weights或显式使用--fast-watershed")
    with weights.open("rb") as f:
        ok = hashlib.file_digest(f, "sha256").hexdigest() == SHA_CYTO3
    if not ok:
        raise ValueError("本地权重不是已核验的官方cyto3文件，SHA-256不符")
    from importlib.metadata import PackageNotFoundError, version

    try:
        installed = version("cellpose")
    except PackageNotFoundError as exc:
        raise ValueError("请安装 cyto3 可选依赖，或显式使用 --fast-watershed") from exc

    if installed != "3.1.1.1":
        raise ValueError("离线 cyto3 需要 cellpose==3.1.1.1，请检查当前 Python 环境")
    import torch
    from cellpose import models

    if device == "cuda" and not torch.cuda.is_available():
        raise ValueError("请求CUDA，但本机CUDA不可用")
    torch.set_num_threads(min(4, os.cpu_count() or 1))
    torch.manual_seed(42)
    use = device == "cuda" or (device == "auto" and torch.cuda.is_available())
    return models.CellposeModel(gpu=use, pretrained_model=str(weights.resolve()))


def segment(channels, fast, weights, diameter, device):
    if fast:
        return watershed(channels["dapi"], diameter)
    model = load_model(str(Path(weights).resolve()), device)
    a, b, c = (robust_unit(channels[n]) for n in ["panck", "cd8", "dapi"])
    im = np.stack([np.maximum(a, b), c, np.zeros_like(c)], axis=-1)
    if not np.any(im):
        return np.zeros(c.shape, "i4")
    mask = model.eval(
        im,
        channels=[1, 2],
        channel_axis=-1,
        diameter=diameter,
        normalize=False,
        batch_size=4,
        min_size=18,
    )[0]
    return np.asarray(mask, dtype="i4")


def score_cells(mask, channel):
    """取距最近实例边缘2–5px的无细胞像素中位数；局部不足时记录全图背景回退。"""
    yy, xx = np.nonzero(mask)
    if not len(xx):
        return [], None, 0
    labels = mask[yy, xx]
    sizes = np.bincount(labels)
    ids = np.flatnonzero(sizes)
    means = lambda w: np.bincount(labels, weights=w, minlength=len(sizes))[ids] / sizes[ids]
    x, y, signal = means(xx), means(yy), means(channel[yy, xx])
    dist, nearest = ndi.distance_transform_edt(mask == 0, return_indices=True)
    ring = (dist >= 2) & (dist <= 5)
    bg_ids = mask[nearest[0][ring], nearest[1][ring]]
    vals = channel[ring]
    sort = np.lexsort((vals, bg_ids))
    counts = np.bincount(bg_ids, minlength=len(sizes))
    offset = np.cumsum(counts) - counts
    fallback = float(np.median(channel[mask == 0])) if (mask == 0).any() else 0.0
    bg = np.full(len(sizes), fallback)
    occupied = np.flatnonzero(counts)
    if len(occupied):
        n = counts[occupied]
        start = offset[occupied]
        ordered = vals[sort].astype(float)
        bg[occupied] = (ordered[start + (n - 1) // 2] + ordered[start + n // 2]) / 2
    corrected = signal - bg[ids]
    cut = None
    if np.ptp(corrected) > 1e-12:
        lo, hi = float(corrected.min()), float(corrected.max())
        cut8, _ = cv2.threshold(
            np.clip((corrected - lo) / (hi - lo) * 255, 0, 255).astype("u1"),
            0,
            255,
            cv2.THRESH_BINARY + cv2.THRESH_OTSU,
        )
        cut = max(0.0, lo + (cut8 + 1) * (hi - lo) / 255)
    rows = [
        dict(
            id=str(i),
            x=float(x[j]),
            y=float(y[j]),
            area_px=int(sizes[i]),
            raw_mean=float(signal[j]),
            ring_bg=float(bg[i]),
            score=float(corrected[j]),
            background_fallback=bool(not counts[i]),
            initial=int(cut is not None and corrected[j] >= cut and corrected[j] > 0),
        )
        for j, i in enumerate(ids)
    ]
    return rows, cut, int((counts[ids] == 0).sum())
