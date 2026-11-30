"""True coverage of the normal-quantile interval x_bar +- z s / sqrt(n) for normal data.

For normal data T = sqrt(n)(x_bar - mu)/s is exactly Student t with nu = n - 1 degrees of freedom (x_bar and s are
independent, (n - 1)s^2/sigma^2 is chi-square). The interval covers mu iff |T| <= z, so the coverage is
P(|T_nu| <= z). Slutsky's theorem (s -> sigma in probability) only says this tends to 2 Phi(z) - 1.

P(|T_nu| <= t) for integer nu has a finite closed form. With theta = atan(t / sqrt(nu)):
  nu odd:  (2/pi) [theta + sin(theta) cos(theta) (1 + (2/3) cos^2 + (2*4)/(3*5) cos^4 + ...)], nu - 1 terms in all
  nu even: sin(theta) (1 + (1/2) cos^2 + (1*3)/(2*4) cos^4 + ...), up to cos^(nu - 2)
(integrate cos^(nu - 1) u from 0 to theta after the substitution t = sqrt(nu) tan u, by the reduction formula).
Every term is positive, so the sum loses nothing to cancellation; sin and cos^2 are formed directly from t and nu.

Quantile: Newton's method on the closed form, with the density c_nu (1 + t^2/nu)^(-(nu+1)/2) as derivative, from a
normal starting point, safeguarded by a bracket. Smallest n: coverage rises with n, so bisect on n.

Time O(nu) per coverage, O(nu log(1/tol)) for the quantile, O(n* log n*) for the smallest n; space O(1).
"""
import math


def _cover(t, nu):
    """P(|T_nu| <= t) for t >= 0, integer nu >= 1."""
    if t <= 0:
        return 0.0
    r = t * t + nu
    s = t / math.sqrt(r)                  # sin(theta)
    c2 = nu / r                           # cos^2(theta)
    if nu % 2:
        theta = math.atan2(t, math.sqrt(nu))
        if nu == 1:
            return 2 * theta / math.pi
        term = s * math.sqrt(c2)
        acc = term
        for k in range(1, (nu - 1) // 2):
            term *= c2 * (2 * k) / (2 * k + 1)
            acc += term
        return 2 / math.pi * (theta + acc)
    term, acc = s, s
    for k in range(1, nu // 2):
        term *= c2 * (2 * k - 1) / (2 * k)
        acc += term
    return acc


def _log_density_const(nu):
    return math.lgamma((nu + 1) / 2) - math.lgamma(nu / 2) - 0.5 * math.log(nu * math.pi)


def normal_interval_coverage(n, z):
    if n < 2:
        return None
    return _cover(z, n - 1)


def t_critical(n, level):
    if n < 2:
        return None
    nu = n - 1
    lc = _log_density_const(nu)
    lo, hi = 0.0, 1.0
    while _cover(hi, nu) < level:
        lo, hi = hi, hi * 2
    # normal starting point, then Newton inside the bracket
    x = min(max(math.sqrt(2) * _erfinv(level), lo), hi)
    for _ in range(100):
        f = _cover(x, nu) - level
        if f > 0:
            hi = x
        else:
            lo = x
        dens = 2 * math.exp(lc - (nu + 1) / 2 * math.log1p(x * x / nu))
        step = f / dens
        nx = x - step
        if not (lo < nx < hi):
            nx = (lo + hi) / 2
        if abs(nx - x) <= 1e-15 * x or hi - lo <= 1e-15 * hi:
            return nx
        x = nx
    return x


def _erfinv(y):
    """Inverse of erf on (-1, 1), by bisection then Newton (only a starting point is needed)."""
    lo, hi = 0.0, 6.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if math.erf(mid) < y:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def min_n_for_coverage(z, target):
    if target >= math.erf(z / math.sqrt(2)):
        return None
    if _cover(z, 1) >= target:
        return 2
    lo, hi = 1, 2                          # coverage(nu = lo) < target
    while _cover(z, hi) < target:
        lo, hi = hi, hi * 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if _cover(z, mid) >= target:
            hi = mid
        else:
            lo = mid
    return hi + 1
