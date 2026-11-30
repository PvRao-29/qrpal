"""Independent oracle for matches, in exact integers and fractions.

- derangements: inclusion-exclusion, D(n) = sum_k (-1)^k n! / k!  (the reference uses the recursion);
- P(exactly k matches): Jordan's formula  sum_{j >= k} (-1)^(j - k) C(j, k) / j!  (no C(n, k) D(n - k));
- mean and variance of the number of matches: summed over that exact distribution (no indicators);
- check(): every permutation enumerated for n <= 7.
"""
import math
from fractions import Fraction as F
from itertools import permutations


def derangements(n):
    return sum((-1) ** k * (math.factorial(n) // math.factorial(k)) for k in range(n + 1))


def _exactly(n, k):
    return sum(F((-1) ** (j - k) * math.comb(j, k), math.factorial(j)) for j in range(k, n + 1))


def prob_no_match(n):
    return float(_exactly(n, 0))


def prob_exactly_k_matches(n, k):
    return float(_exactly(n, k)) if 0 <= k <= n else 0.0


def expected_matches(n):
    return float(sum(k * _exactly(n, k) for k in range(n + 1)))


def variance_matches(n):
    dist = [_exactly(n, k) for k in range(n + 1)]
    mean = sum(k * p for k, p in enumerate(dist))
    return float(sum(k * k * p for k, p in enumerate(dist)) - mean * mean)


def check(ref):
    fails = []
    for n in range(1, 8):
        counts = [0] * (n + 1)
        for perm in permutations(range(n)):
            counts[sum(1 for i, x in enumerate(perm) if i == x)] += 1
        if ref["derangements"](n) != counts[0]:
            fails.append(f"derangements({n}) != enumerated {counts[0]}")
        for k in range(n + 1):
            if abs(ref["prob_exactly_k_matches"](n, k) - counts[k] / math.factorial(n)) > 1e-12:
                fails.append(f"P(exactly {k} of {n}) disagrees with enumeration")
    return fails
