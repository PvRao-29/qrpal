"""Independent oracle for Threes: brute force over every ordered roll and every choice of dice to keep.

E(n) = average over all 6^n ordered rolls of  min over non-empty subsets S of the dice rolled of
       [score of S + E(n - |S|)],   score(3) = 0, score(f) = f otherwise,
in exact fractions. Every subset is tried, not only "the lowest j dice" as the reference assumes, so this also
checks that structural claim. best_keep tries every subset too (ties go to fewer dice). Covers up to 6 dice for
the value; best_keep on up to 7 dice only needs E(0..6).
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product


def _score(f):
    return 0 if f == 3 else f


@lru_cache(maxsize=None)
def _E(n):
    if n == 0:
        return F(0)
    prev = [_E(k) for k in range(n)]
    total = F(0)
    best_by_sorted = {}
    for roll in product(range(1, 7), repeat=n):
        key = tuple(sorted(roll))
        if key not in best_by_sorted:
            s = [_score(f) for f in key]
            best = None
            for mask in range(1, 1 << n):
                kept = sum(s[i] for i in range(n) if mask >> i & 1)
                size = bin(mask).count("1")
                cost = kept + prev[n - size]
                if best is None or cost < best:
                    best = cost
            best_by_sorted[key] = best
        total += best_by_sorted[key]
    return total / 6 ** n


def threes_value(dice):
    return float(_E(dice))


def best_keep(roll):
    n = len(roll)
    prev = [_E(k) for k in range(n)]
    best = None
    for mask in range(1, 1 << n):
        idx = [i for i in range(n) if mask >> i & 1]
        cost = sum(_score(roll[i]) for i in idx) + prev[n - len(idx)]
        cand = (cost, len(idx), sorted(roll[i] for i in idx))
        if best is None or cand[:2] < best[:2]:
            best = cand
    return best[2]


def covers(t):
    if t["call"] == "threes_value":
        return t["args"][0] <= 6
    return True
