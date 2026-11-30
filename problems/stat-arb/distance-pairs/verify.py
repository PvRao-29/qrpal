"""Independent oracle for the distance method, in exact rational arithmetic.

Every price becomes a Fraction, so normalised paths, distances and gaps are exact; pairs are ranked by sorting the
exact distances (Python's tuple order then breaks ties by (i, j)). The trading rule compares the squared gap with
threshold^2 * variance exactly (sign handled separately), so no rounding can move a decision. check() tests the
properties the reference must have: the distance is symmetric and unchanged when a price path is rescaled, and a
stock paired with its own scaled copy is at distance zero.
"""
from fractions import Fraction as F


def _norm(prices):
    if not prices or prices[0] <= 0:
        return None
    p0 = F(prices[0])
    return [F(p) / p0 for p in prices]


def normalised_path(prices):
    n = _norm(prices)
    return None if n is None else [float(v) for v in n]


def _ssd(a, b):
    x, y = _norm(a), _norm(b)
    if x is None or y is None or len(x) != len(y):
        return None
    return sum((u - v) ** 2 for u, v in zip(x, y))


def ssd(prices_a, prices_b):
    s = _ssd(prices_a, prices_b)
    return None if s is None else float(s)


def closest_pairs(prices, k):
    all_pairs = sorted((_ssd(prices[i], prices[j]), i, j) for i in range(len(prices)) for j in range(i + 1, len(prices)))
    return [[i, j] for _, i, j in all_pairs[:k]]


def divergence_positions(prices_a, prices_b, formation, threshold):
    a, b = _norm(prices_a), _norm(prices_b)
    if a is None or b is None or len(a) != len(b) or not 2 <= formation <= len(a):
        return None
    d = [u - v for u, v in zip(a, b)]
    m = sum(d[:formation]) / formation
    var = sum((x - m) ** 2 for x in d[:formation]) / formation
    if var == 0:
        return None
    thr2 = F(threshold) ** 2 * var

    def beyond(x):        # +1 if x > band, -1 if x < -band, else 0
        return 0 if x * x <= thr2 else (1 if x > 0 else -1)

    pos, out = 0, []
    for x in d[formation:]:
        if pos == 1:
            pos = 0 if x >= 0 else 1
        elif pos == -1:
            pos = 0 if x <= 0 else -1
        else:
            pos = -beyond(x)
        out.append(pos)
    return out


def check(ref):
    import random
    rng = random.Random(7)
    fails = []
    for trial in range(30):
        n = rng.randint(1, 40)
        a = [round(rng.uniform(5, 50), 2) for _ in range(n)]
        b = [round(rng.uniform(5, 50), 2) for _ in range(n)]
        s1, s2 = ref["ssd"](a, b), ref["ssd"](b, a)
        if abs(s1 - s2) > 1e-12 * max(1, abs(s1)):
            fails.append(f"ssd is not symmetric (trial {trial})")
        c = rng.choice([0.5, 3.0, 7.25])
        s3 = ref["ssd"]([c * p for p in a], b)
        if abs(s3 - s1) > 1e-9 * max(1e-12, abs(s1)) + 1e-12:
            fails.append(f"rescaling a price path changes ssd (trial {trial})")
        if ref["ssd"](a, [c * p for p in a]) > 1e-20:
            fails.append(f"a stock and its scaled copy are not at distance 0 (trial {trial})")
    return fails
