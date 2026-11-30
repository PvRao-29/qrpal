"""Normal CDF and its inverse, accurate in both tails.

CDF. Phi(x) = erfc(-x / sqrt 2) / 2. The tempting form (1 + erf(x / sqrt 2)) / 2 is the same number on paper,
but for x = -10 it computes 1 + (-1 + 1.5e-23), and the tail is rounded away. erfc returns the small number
directly, so the lower tail keeps full relative precision.

Quantile. Phi has no closed-form inverse, so solve Phi(x) = p numerically. Two decisions make it accurate:

1. Always work in the lower tail. For p > 1/2 use symmetry: quantile(p) = -quantile(1 - p). The subtraction
   1 - p is exact in floating point for p in [1/2, 1], so no information is lost. Solving Phi(x) = p directly for
   p close to 1 cannot work: floats near 1 are 1.1e-16 apart, so Phi(x) is a staircase there.
2. Bisection on [-40, 0] with the erfc-based CDF: Phi is increasing, Phi(-40) underflows to 0 < p and
   Phi(0) = 1/2 >= p. Each step halves the bracket; 49 steps shrink it from 40 to below 1e-13.

two_sided_z: the central interval of probability c leaves (1 - c) / 2 in each tail, so z = -quantile((1 - c) / 2).
Computing quantile((1 + c) / 2) instead would round the tail away for c near 1.

prob_within: P(|Z| <= k) = erf(k / sqrt 2).

Time: about 50 CDF evaluations per quantile. Space O(1).
"""
import math

_SQRT2 = math.sqrt(2.0)


def normal_cdf(x: float) -> float:
    return 0.5 * math.erfc(-x / _SQRT2)


def normal_quantile(p: float) -> float:
    if p > 0.5:
        return -normal_quantile(1.0 - p)
    lo, hi = -40.0, 0.0                      # Phi(lo) < p <= Phi(hi)
    while hi - lo > 1e-13:
        mid = (lo + hi) / 2
        if normal_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def two_sided_z(confidence: float) -> float:
    return -normal_quantile((1.0 - confidence) / 2)


def prob_within(k: float) -> float:
    return math.erf(k / _SQRT2)
