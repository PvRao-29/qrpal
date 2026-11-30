"""Independent oracle for dice-sums, in exact integers and fractions.

The number of ways n dice with faces 1..s can total T is, by inclusion-exclusion over the faces that would exceed
s (stars and bars with an upper bound),
    ways(T) = sum_k (-1)^k C(n, k) C(T - n - k s + n - 1, n - 1),   over k with T - n - k s >= 0.
The distribution, and the mean, variance and tail read off it (sums over the exact distribution, not the closed
forms), all follow.
"""
from fractions import Fraction as F
from math import comb


def _ways(n, s, T):
    m = T - n
    return sum((-1) ** k * comb(n, k) * comb(m - k * s + n - 1, n - 1) for k in range(n + 1) if m - k * s >= 0)


def _dist(n, s):
    total = s ** n
    return [F(_ways(n, s, T), total) for T in range(n, n * s + 1)]


def sum_distribution(n, sides):
    return [float(p) for p in _dist(n, sides)]


def sum_mean_variance(n, sides):
    d = _dist(n, sides)
    mean = sum((n + i) * p for i, p in enumerate(d))
    var = sum((n + i - mean) ** 2 * p for i, p in enumerate(d))
    return [float(mean), float(var)]


def prob_sum_at_least(n, sides, t):
    d = _dist(n, sides)
    return float(sum(p for i, p in enumerate(d) if n + i >= t))
