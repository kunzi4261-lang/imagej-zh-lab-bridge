"""与旧工作台相同的闭合折线判定、组织学代理轮廓和质心距离。"""

import cv2
import numpy as np
from scipy import ndimage as ndi


def simple_polygon(vertices):
    """逐边检验，非相邻边端点接触或共线重叠也视为不合法。"""
    pts = np.asarray(vertices, dtype=float)
    if pts.ndim != 2 or pts.shape[1] != 2 or len(pts) < 3 or not np.isfinite(pts).all():
        return False
    if len(set(map(tuple, pts))) != len(pts):
        return False
    end = np.roll(pts, -1, axis=0)
    area2 = (pts[:, 0] * end[:, 1] - pts[:, 1] * end[:, 0]).sum()
    if abs(area2) <= 1e-9:
        return False

    def cross(a, b, c):
        v = b - a
        w = c - a
        return v[..., 0] * w[..., 1] - v[..., 1] * w[..., 0]

    def touch(a, b, c, s):
        return (np.abs(s) <= 1e-9) & np.all(
            (c >= np.minimum(a, b) - 1e-9) & (c <= np.maximum(a, b) + 1e-9), axis=1
        )

    for i in range(len(pts) - 2):
        a, b = pts[i], end[i]
        js = np.arange(i + 2, len(pts) - (i == 0))
        c, d = pts[js], end[js]
        ac, ad = cross(a, b, c), cross(a, b, d)
        ca, cb = cross(c, d, a), cross(c, d, b)
        if np.any(
            (ac * ad < 0) & (ca * cb < 0)
            | touch(a, b, c, ac)
            | touch(a, b, d, ad)
            | touch(c, d, a, ca)
            | touch(c, d, b, cb)
        ):
            return False
    return True


def robust_unit(plane):
    a = np.asarray(plane, dtype=np.float32)
    lo, hi = np.percentile(a, [1, 99.5])
    if hi <= lo:
        lo, hi = float(a.min()), float(a.max())
    if hi <= lo:
        return np.zeros(a.shape, dtype="f4")
    return np.clip((a - lo) / (hi - lo), 0, 1)


def contour(component, offset):
    """依次简化；若像素尖刺导致自触，退至凸包并报告修复方式。"""
    cs, _ = cv2.findContours(component.astype("u1"), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cs:
        return None, None
    raw = max(cs, key=cv2.contourArea)
    for eps in (1.0, 1.5, 2.0, 3.0, 5.0, 8.0, 12.0):
        arr = cv2.approxPolyDP(raw, eps, True).reshape(-1, 2)
        if simple_polygon(arr):
            return (arr + offset).tolist(), f"轮廓简化{eps:g}px"
    hull = cv2.convexHull(raw).reshape(-1, 2)
    if simple_polygon(hull):
        return (hull + offset).tolist(), "凸包修复"
    return None, None


def nests_from_ck(image, min_area=24):
    """对平滑后的单通道CK做Otsu，再按四连通前景像素分巢；孔洞保留在面积账。"""
    smooth = ndi.gaussian_filter(robust_unit(image), 2.0)
    val = np.round(255 * smooth).astype("u1")
    cut, binmask = cv2.threshold(val, 0, 1, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    if val.min() == val.max():
        binmask[:] = 0
    b = ndi.binary_closing(binmask, structure=np.ones((3, 3), bool), border_value=0)
    lab, count = ndi.label(b)
    sizes = np.bincount(lab.ravel())
    result = np.zeros(b.shape, dtype="u1")
    nests = []
    for k, sl in enumerate(ndi.find_objects(lab), 1):
        if sl is None or sizes[k] < min_area:
            continue
        sub = lab[sl] == k
        off = np.array([sl[1].start, sl[0].start])
        poly, repair = contour(sub, off)
        if poly is None:
            continue
        result[sl][sub] = 255
        arr = np.asarray(poly, dtype=float)
        perimeter = float(np.linalg.norm(arr - np.roll(arr, 1, axis=0), axis=1).sum())
        canvas = np.zeros(sub.shape, dtype="u1")
        cv2.fillPoly(canvas, [(arr - off).astype("i4")], 1)
        iou = np.sum(sub & canvas.astype(bool)) / np.sum(sub | canvas.astype(bool))
        nests.append(
            dict(
                vertices=poly,
                area_px=int(sizes[k]),
                perimeter_px=perimeter,
                repair=repair,
                polygon_mask_iou=float(iou),
            )
        )
    nests.sort(key=lambda s: -s["area_px"])
    return result, nests, float(cut / 255)


def boundary_distances(x, y, vertices):
    """计算与工作台一致的质心到任一封闭轮廓线段的无符号欧氏距离。"""
    arr = np.asarray(vertices, float)
    dist = np.full(np.asarray(x).shape, np.inf)
    for (ax, ay), (bx, by) in zip(arr, np.roll(arr, -1, axis=0)):
        dx, dy = bx - ax, by - ay
        u = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
        dist = np.minimum(dist, np.hypot(x - ax - u * dx, y - ay - u * dy))
    return dist
