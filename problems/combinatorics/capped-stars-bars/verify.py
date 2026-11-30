"""Independent oracle for capped stars and bars: no inclusion-exclusion at all.

- Brute force (itertools.product over every part's range) when the search space has at most 2 * 10^5 points.
- Otherwise the generating function prod_i (x^l_i + ... + x^h_i) expanded one factor at a time: multiplying by a
  block of consecutive powers is a sliding-window sum over the running coefficient list (a prefix-sum DP), in exact
  integers, for totals up to 10^5.
- dice_sum_prob: the same expansion for (x + ... + x^s)^d, divided exactly by s^d.
Tests with totals or ranges in the billions are beyond the expansion and are skipped (covers).
check(): count_capped against the single-cap formula C(t + r - 1, r - 1) when the cap cannot bind, and the
reflection symmetry N(t) = N(r c - t).
"""
import itertools
import math
from fractions import Fraction


def _expand(total, ranges):
    """Number of solutions of sum x_i = total with x_i in [l_i, h_i] (all l_i >= 0), by the prefix-sum DP."""
    poly = [1] + [0] * total
    for l, h in ranges:
        pre = [0]
        for v in poly:
            pre.append(pre[-1] + v)
        new = [0] * (total + 1)
        for s in range(total + 1):
            lo, hi = s - h, s - l           # previous sums that can step to s
            if hi < 0:
                continue
            new[s] = pre[hi + 1] - pre[max(lo, 0)]
        poly = new
    return poly[total]


def _brute(total, ranges):
    return sum(1 for xs in itertools.product(*[range(l, h + 1) for l, h in ranges]) if sum(xs) == total)


def _space(ranges):
    out = 1
    for l, h in ranges:
        out *= h - l + 1
    return out


def count_bounded(total, lows, highs):
    ranges = list(zip(lows, highs))
    if any(h < l for l, h in ranges):
        return 0
    if _space(ranges) <= 2 * 10 ** 5:
        return _brute(total, ranges)
    shift = sum(lows)
    t = total - shift
    if t < 0:
        return 0
    return _expand(t, [(0, h - l) for l, h in ranges])


def count_capped(total, parts, cap):
    if total < 0:
        return 0
    return count_bounded(total, [0] * parts, [cap] * parts)


def dice_sum_prob(dice, sides, total):
    if total < dice or total > dice * sides:
        return 0.0
    if sides ** dice <= 2 * 10 ** 5:
        n = _brute(total, [(1, sides)] * dice)
    else:
        n = _expand(total - dice, [(0, sides - 1)] * dice)
    return float(Fraction(n, sides ** dice))


def covers(t):
    a = t["args"]
    if t["call"] == "count_capped":
        return a[0] <= 10 ** 5
    if t["call"] == "count_bounded":
        return a[0] - sum(a[1]) <= 10 ** 5
    return a[2] - a[0] <= 10 ** 5


def check(ref):
    fails = []
    for r in range(1, 8):
        for c in range(0, 6):
            for t in range(0, r * c + 1):
                if ref["count_capped"](t, r, c) != ref["count_capped"](r * c - t, r, c):
                    fails.append(f"count_capped not symmetric at {(t, r, c)}")
            for t in range(0, c + 1):
                if ref["count_capped"](t, r, c) != math.comb(t + r - 1, r - 1):
                    fails.append(f"count_capped wrong where the cap cannot bind {(t, r, c)}")
    return fails
