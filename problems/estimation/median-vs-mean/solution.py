"""Asymptotic relative efficiency of the sample median against the sample mean.

For a density f symmetric about m with variance sigma^2: Var(mean) = sigma^2 / n and, asymptotically,
Var(median) = 1 / (4 n f(m)^2) (the median is a sample quantile; its error is Bernoulli noise in the count below
m, of variance 1/(4n), divided by the density that converts counts into distance). So
    ARE(median : mean) = Var(mean) / Var(median) = 4 f(m)^2 sigma^2.

Contaminated normal (1 - eps) N(0, 1) + eps N(0, k^2): f(0) = ((1 - eps) + eps / k) / sqrt(2 pi) and
sigma^2 = (1 - eps) + eps k^2, so ARE = (2 / pi) ((1 - eps) + eps / k)^2 ((1 - eps) + eps k^2).

Student t_nu (nu > 2): f(0) = G / sqrt(nu pi) with G = Gamma((nu + 1) / 2) / Gamma(nu / 2) and sigma^2 = nu / (nu - 2),
so ARE = 4 G^2 / (pi (nu - 2)). For large nu, lgamma(x + 1/2) - lgamma(x) is a difference of two huge numbers;
it is computed instead from Stirling's series, in a form whose absolute error stays at rounding level.
For nu <= 2 the mean has infinite variance: None.

Break-even: g(eps) = ARE / (2 / pi) is a cubic with g(0) = g(1) = 1 and a single maximum in (0, 1) (for k != 1).
Its maximiser solves the quadratic g'(eps) = 0; if g there is below pi / 2 the median never catches up, otherwise
the crossing on the rising branch is found by bisection.

Time O(1).
"""
import math

_STIRLING = (1 / 12, -1 / 360, 1 / 1260, -1 / 1680, 1 / 1188, -691 / 360360)


def _stirling_tail(x):
    return sum(c / x ** (2 * i + 1) for i, c in enumerate(_STIRLING))


def _log_gamma_ratio(x):
    """log Gamma(x + 1/2) - log Gamma(x)."""
    if x < 25:
        return math.lgamma(x + 0.5) - math.lgamma(x)
    # (x) log(x + 1/2) - (x - 1/2) log x - 1/2 + tail(x + 1/2) - tail(x), rearranged to avoid big cancellations
    return (x * math.log1p(0.5 / x) - 0.5) + 0.5 * math.log(x) + (_stirling_tail(x + 0.5) - _stirling_tail(x))


def are_contaminated(eps, k):
    a = (1 - eps) + eps / k
    return (2 / math.pi) * a * a * ((1 - eps) + eps * k * k)


def are_student_t(nu):
    if nu <= 2:
        return None
    g2 = math.exp(2 * _log_gamma_ratio(nu / 2))
    return 4 * g2 / (math.pi * (nu - 2))


def breakeven_contamination(k):
    if k == 1:
        return None
    # g(e) = (1 + a e)^2 (1 + b e), a = 1/k - 1, b = k^2 - 1;  g'(e) = (1 + a e)(2a (1 + b e) + b (1 + a e))
    a, b = 1 / k - 1, k * k - 1
    g = lambda e: (1 + a * e) ** 2 * (1 + b * e)
    # roots of 2a (1 + b e) + b (1 + a e) = 0 (linear in e), the other factor vanishes at e = -1/a >= 1
    emax = -(2 * a + b) / (3 * a * b)
    if not (0 < emax < 1) or g(emax) < math.pi / 2:
        return None
    lo, hi = 0.0, emax
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if g(mid) >= math.pi / 2:
            hi = mid
        else:
            lo = mid
        if hi - lo <= 1e-17:
            break
    return hi
