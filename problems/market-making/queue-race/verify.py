"""Independent oracle for queue-race: count terminal paths (negative binomial), exact, no DP table.

With a = ahead + 1 bid events needed and b = opposite ask events allowed:
- fills when the a-th bid event comes after k < b ask events: probability C(a - 1 + k, k) p^a (1 - p)^k, length a + k;
- ends unfilled when the b-th ask event comes after j < a bid events: C(b - 1 + j, j) (1 - p)^b p^j, length b + j.
The fill probability and the expected length are exact sums over these outcomes.
"""
from fractions import Fraction as F
from math import comb


def _outcomes(ahead, opposite, p):
    p = F(p)
    q, a, b = 1 - p, ahead + 1, opposite
    fills = [(a + k, comb(a - 1 + k, k) * p ** a * q ** k) for k in range(b)]
    loses = [(b + j, comb(b - 1 + j, j) * q ** b * p ** j) for j in range(a)]
    return fills, loses


def fill_probability(ahead, opposite, p):
    fills, _ = _outcomes(ahead, opposite, p)
    return float(sum(w for _, w in fills))


def expected_events(ahead, opposite, p):
    fills, loses = _outcomes(ahead, opposite, p)
    return float(sum(n * w for n, w in fills + loses))
