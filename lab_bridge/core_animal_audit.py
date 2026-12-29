"""动物为统计单位。用精确分数保留并列，检验与渲染解耦。"""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from math import comb, erfc, lcm, sqrt
from statistics import mean


def fraction(n, d):
    return Fraction(int(n), int(d)) if d else None


def average(values):
    vals = [v for v in values if v is not None]
    return mean(vals) if vals else None


def exact_permutation(a, b):
    """双侧均值差标签置换。以整数子集和计数，整段满足条件时直接用组合数。"""
    na, nb = len(a), len(b)
    if not na or not nb:
        return None, 0, 0
    values = [Fraction(v) for v in [*a, *b]]
    scale = lcm(*(v.denominator for v in values))
    nums = [int(v * scale) for v in values]
    k = min(na, nb)
    observed = sum(nums[:na]) if k == na else sum(nums[na:])
    nums.sort()
    m = len(nums)
    prefix = [0]
    for v in nums:
        prefix.append(prefix[-1] + v)
    target = k * prefix[-1]
    dev = abs(m * observed - target)
    total = comb(m, k)
    if not dev:
        return Fraction(1), total, total

    @lru_cache(maxsize=32768)
    def le(i, left, room):
        if not left:
            return int(room >= 0)
        if m - i < left or prefix[i + left] - prefix[i] > room:
            return 0
        if prefix[m] - prefix[m - left] <= room:
            return comb(m - i, left)
        return le(i + 1, left, room) + le(i + 1, left - 1, room - nums[i])

    # 等于观测绝对差的两端都计入，不采用加一近似。
    low = (target - dev) // m
    just_below_high = (target + dev - 1) // m
    extreme = le(0, k, low) + total - le(0, k, just_below_high)
    return Fraction(extreme, total), extreme, total


def mann_whitney(a, b):
    """U 采用第一组方向，双侧渐近 p 含并列校正与 0.5 连续性校正。"""
    if not a or not b:
        return None, None
    na, nb = len(a), len(b)
    equal_half = sum((2 if x > y else int(x == y)) for x in a for y in b)
    u = equal_half / 2
    n = na + nb
    tie = sum(t**3 - t for t in Counter([*a, *b]).values())
    var = na * nb / 12 * (n + 1 - tie / (n * (n - 1)))
    if var <= 0:
        return u, 1.0
    return u, erfc(max(0.0, abs(u - na * nb / 2) - 0.5) / sqrt(2 * var))


def aggregate(fields):
    """动物内先合并分子分母或先算视野率，不把不同视野当成独立动物。"""
    animals = defaultdict(list)
    for f in fields:
        animals[f["animal"]].append(f)
    rows = []
    for animal, ls in sorted(animals.items()):
        groups = {f["group"] for f in ls}
        if len(groups) != 1:
            raise ValueError("动物被映射到多个组：" + animal)
        for endpoint in ("细胞池化", "视野等权"):
            r = dict(animal=animal, group=next(iter(groups)), endpoint=endpoint, n_fov=len(ls))
            for stage in ("before", "after"):
                nums = [f[stage + "_num"] for f in ls]
                dens = [f[stage + "_den"] for f in ls]
                r[stage + "_num"], r[stage + "_den"] = sum(nums), sum(dens)
                r[stage + "_valid"] = sum(d > 0 for d in dens)
                r[stage] = (
                    fraction(sum(nums), sum(dens))
                    if endpoint == "细胞池化"
                    else average([fraction(n, d) for n, d in zip(nums, dens)])
                )
            r["delta"] = r["after"] - r["before"] if None not in (r["after"], r["before"]) else None
            pairs = [f for f in ls if f["before_den"] and f["after_den"]]
            r["paired_fov"] = len(pairs)
            r["paired_mean_delta"] = average(
                [
                    fraction(f["after_num"], f["after_den"])
                    - fraction(f["before_num"], f["before_den"])
                    for f in pairs
                ]
            )
            for k in ("stage1", "stage2", "reviewed", "changed", "uncertain", "geometry_changed"):
                r[k] = sum(f[k] for f in ls)
            rows.append(r)
    return rows


def compare(rows):
    groups = sorted({r["group"] for r in rows})
    out = []
    for endpoint in ("细胞池化", "视野等权"):
        for stage in ("before", "after", "delta"):
            for ga, gb in combinations(groups, 2):

                def values(g):
                    return [
                        r[stage]
                        for r in rows
                        if r["group"] == g and r["endpoint"] == endpoint and r[stage] is not None
                    ]

                a, b = values(ga), values(gb)
                u, pu = mann_whitney(a, b)
                pp, extreme, total = exact_permutation(a, b)
                out.append(
                    dict(
                        endpoint=endpoint,
                        stage=stage,
                        group_a=ga,
                        group_b=gb,
                        n_a=len(a),
                        n_b=len(b),
                        effect=mean(a) - mean(b) if a and b else None,
                        u=u,
                        mw_p=pu,
                        exact_p=pp,
                        extreme=extreme,
                        permutations=total,
                    )
                )
    return out
