"""Independent oracle for cross-sectional ranks, by counting instead of sorting.

The average rank of a value is 1 + (number of present values strictly below it) + (number of other present values
equal to it) / 2, computed exactly with Fractions for every name (O(n^2), no sort). Rank weights and group means are
then exact rational arithmetic. check() confirms on the reference that rank weights sum to 0 and their absolute
values to 1, and that they are unchanged by any increasing transform of the values.
"""
from fractions import Fraction as F


def _ranks(values):
    pres = [F(v) for v in values if v is not None]
    out = []
    for v in values:
        if v is None:
            out.append(None)
            continue
        x = F(v)
        below = sum(1 for u in pres if u < x)
        equal = sum(1 for u in pres if u == x) - 1
        out.append(1 + below + F(equal, 2))
    return out


def average_ranks(values):
    return [None if r is None else float(r) for r in _ranks(values)]


def rank_weights(values):
    r = _ranks(values)
    n = sum(1 for v in r if v is not None)
    if n < 2:
        return None
    c = [None if v is None else v - F(n + 1, 2) for v in r]
    gross = sum(abs(v) for v in c if v is not None)
    if gross == 0:
        return None
    return [0.0 if v is None else float(v / gross) for v in c]


def demean_by_group(values, groups):
    out = []
    for v, g in zip(values, groups):
        if v is None:
            out.append(None)
            continue
        members = [F(u) for u, h in zip(values, groups) if h == g and u is not None]
        out.append(float(F(v) - sum(members) / len(members)))
    return out


def check(ref):
    import math
    import random
    rng = random.Random(6)
    fails = []
    for trial in range(30):
        n = rng.randint(2, 80)
        v = [None if rng.random() < 0.1 else round(rng.gauss(0, 1), 1) for _ in range(n)]
        w = ref["rank_weights"](v)
        if w is None:
            continue
        if abs(sum(w)) > 1e-12 or abs(sum(abs(x) for x in w) - 1) > 1e-12:
            fails.append(f"rank weights do not sum to 0 with gross 1 (trial {trial})")
        w2 = ref["rank_weights"]([None if x is None else math.exp(3 * x) for x in v])
        if any(abs(a - b) > 1e-12 for a, b in zip(w, w2)):
            fails.append(f"rank weights change under an increasing transform (trial {trial})")
    return fails
