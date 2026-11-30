"""Independent oracle for max-of-dice, in exact fractions, without tail sums.

- The pmf of the maximum is built one die at a time: after adding a die,
      P(max = m) <- P(old max = m) * m / s + P(old max < m) * 1 / s;
  the minimum has its own mirror-image recursion (not taken from the maximum by symmetry). Expectations and
  P(max = m) are read off these pmfs.
- E[j-th smallest of n uniforms]: integrate x times the density n C(n-1, j-1) x^(j-1) (1 - x)^(n-j) by expanding
  (1 - x)^(n-j) and integrating each monomial exactly (alternating sums, exact in fractions).
"""
from fractions import Fraction as F
from math import comb


def _max_pmf(s, k):
    pmf = [F(0)] + [F(1, s)] * s                     # one die
    for _ in range(k - 1):
        cdf, new = F(0), [F(0)] * (s + 1)
        for m in range(1, s + 1):
            new[m] = pmf[m] * F(m, s) + cdf * F(1, s)
            cdf += pmf[m]
        pmf = new
    return pmf


def _min_pmf(s, k):
    pmf = [F(0)] + [F(1, s)] * s
    for _ in range(k - 1):
        above, new = F(0), [F(0)] * (s + 2)
        for m in range(s, 0, -1):                      # above = P(old min > m)
            new[m] = pmf[m] * F(s - m + 1, s) + above * F(1, s)
            above += pmf[m]
        pmf = new[: s + 1]
    return pmf


def expected_max(sides, k):
    return float(sum(m * p for m, p in enumerate(_max_pmf(sides, k))))


def expected_min(sides, k):
    return float(sum(m * p for m, p in enumerate(_min_pmf(sides, k))))


def prob_max_equals(sides, k, m):
    return float(_max_pmf(sides, k)[m])


def expected_order_stat(n, j):
    c = n * comb(n - 1, j - 1)
    total = sum(F((-1) ** i * comb(n - j, i), j + i + 1) for i in range(n - j + 1))   # integral of x^j (1-x)^(n-j)
    return float(c * total)


def covers(t):
    if t["call"] == "expected_order_stat":
        return t["args"][0] <= 400
    return True
