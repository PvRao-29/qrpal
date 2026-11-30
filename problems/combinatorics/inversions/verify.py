"""Independent oracle for inversion counts.

- n <= 8: every permutation is listed and its inversions counted pair by pair.
- Larger n: the generating function in its quotient form, prod_{i=1}^{n} (1 - x^i) / (1 - x)^n. The numerator is
  expanded by n sparse multiplications (subtract the series shifted by i), then the division by (1 - x)^n is n
  running prefix sums. Exact integers, truncated at the degree needed. P(at most k) divides the sum exactly by n!.
- Mean and variance for 9 <= n <= 60 from that exact distribution, by direct summation; for n <= 8 from the listing.
check(): the counts are symmetric (k <-> C(n, 2) - k) and sum to n!.
"""
import itertools
import math
from fractions import Fraction


def _brute(n):
    out = {}
    for p in itertools.permutations(range(n)):
        inv = sum(1 for i in range(n) for j in range(i + 1, n) if p[i] > p[j])
        out[inv] = out.get(inv, 0) + 1
    return out


def _gf(n, kmax):
    poly = [1] + [0] * kmax
    for i in range(1, n + 1):
        for d in range(kmax, i - 1, -1):     # multiply by (1 - x^i)
            poly[d] -= poly[d - i]
    for _ in range(n):                       # divide by (1 - x), n times
        run = 0
        for d in range(kmax + 1):
            run += poly[d]
            poly[d] = run
    return poly


def inversion_count(n, k):
    if n <= 8:
        return _brute(n).get(k, 0)
    if k < 0 or k > n * (n - 1) // 2:
        return 0
    return _gf(n, k)[k]


def prob_at_most_inversions(n, k):
    if n <= 8:
        b = _brute(n)
        return float(Fraction(sum(v for j, v in b.items() if j <= k), math.factorial(n)))
    top = n * (n - 1) // 2
    if k < 0:
        return 0.0
    k = min(k, top)
    return float(Fraction(sum(_gf(n, k)), math.factorial(n)))


def inversion_mean_var(n):
    if n <= 8:
        dist = _brute(n)
    elif n <= 60:
        dist = dict(enumerate(_gf(n, n * (n - 1) // 2)))
    else:
        return None
    N = sum(dist.values())
    m = Fraction(sum(k * v for k, v in dist.items()), N)
    var = Fraction(sum(k * k * v for k, v in dist.items()), N) - m * m
    return [float(m), float(var)]


def covers(t):
    return t["call"] != "inversion_mean_var" or t["args"][0] <= 60


def check(ref):
    fails = []
    for n in (5, 9, 13):
        top = n * (n - 1) // 2
        row = [ref["inversion_count"](n, k) for k in range(top + 1)]
        if row != row[::-1]:
            fails.append(f"inversion counts of {n} are not symmetric")
        if sum(row) != math.factorial(n):
            fails.append(f"inversion counts of {n} do not sum to n!")
    return fails
