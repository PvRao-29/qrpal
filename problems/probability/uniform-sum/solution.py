"""Sums of uniforms.

Let N be the number of draws needed for the running sum to exceed x. N > n exactly when the first n draws
sum to at most x, and for 0 <= x <= 1 that region is a corner simplex of the unit cube with volume x^n / n!:

    E[N] = sum_{n>=0} P(N > n) = sum_{n>=0} x^n / n! = e^x

(Same thing from first-step analysis: f(x) = 1 + integral_0^x f(t) dt, so f' = f, f(0) = 1.)

For x > 1 the simplex {u_i >= 0, sum u_i <= x} pokes out of the cube. Inclusion-exclusion over which
coordinates exceed 1 (each such set of k coordinates leaves a simplex of side x - k) gives the Irwin-Hall CDF

    P(U_1 + ... + U_n <= x) = (1/n!) * sum_{k=0}^{floor(x)} (-1)^k C(n, k) (x - k)^n

The sum alternates, so it is evaluated here in exact rational arithmetic and rounded once at the end.

Time O(1) for expected_draws; O(n) big-number terms for the CDF. Space O(1).
"""
import math
from fractions import Fraction


def expected_draws(x: float) -> float:
    return math.exp(x)


def prob_sum_below(n: int, x: float) -> float:
    if x <= 0:
        return 0.0
    if x >= n:
        return 1.0
    xf = Fraction(x)
    total = sum((-1) ** k * math.comb(n, k) * (xf - k) ** n for k in range(math.floor(xf) + 1))
    return float(total / math.factorial(n))
