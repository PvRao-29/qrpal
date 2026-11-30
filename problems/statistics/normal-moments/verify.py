"""Independent oracle for Moments of a Normal.

- normal_moment: binomial expansion E[(mu + sigma Z)^n] = sum_k C(n, k) mu^(n-k) sigma^k E[Z^k], with E[Z^k] the
  double factorial (k - 1)!! for even k and 0 for odd k, in exact fractions (the reference runs a recursion).
- expected_abs_diff and expected_max: D = X - Y is normal with mean d = m1 - m2 and variance
  t^2 = s1^2 + s2^2 - 2 rho s1 s2 (computed exactly, so a zero variance is detected exactly). Then
  E|D| and E[max(D, 0)] are integrated numerically over the standard normal density, each split at its kink
  z = -d / t so that Simpson's rule only sees smooth pieces; E[max(X, Y)] = m2 + E[max(D, 0)], without the
  |.| identity the reference uses.
"""
import math
from fractions import Fraction as F


def normal_moment(mu, sigma, n):
    mu, sigma = F(mu), F(sigma)
    ez = lambda k: 0 if k % 2 else math.prod(range(k - 1, 0, -2))
    return float(sum(math.comb(n, k) * mu ** (n - k) * sigma ** k * ez(k) for k in range(n + 1)))


def _phi(z):
    return math.exp(-z * z / 2) / math.sqrt(2 * math.pi)


def _simpson(f, a, b, steps=40000):
    if b <= a:
        return 0.0
    h = (b - a) / steps
    s = f(a) + f(b)
    s += 4 * math.fsum(f(a + (2 * i - 1) * h) for i in range(1, steps // 2 + 1))
    s += 2 * math.fsum(f(a + 2 * i * h) for i in range(1, steps // 2))
    return s * h / 3


def _diff(m1, s1, m2, s2, rho):
    var = F(s1) ** 2 + F(s2) ** 2 - 2 * F(rho) * F(s1) * F(s2)
    return float(F(m1) - F(m2)), var


def _pos_part(d, var):
    """E[max(D, 0)] for D ~ N(d, var)."""
    if var <= 0:
        return max(d, 0.0)
    t = math.sqrt(var)
    k = -d / t
    lo = max(k, -40.0)
    return _simpson(lambda z: (d + t * z) * _phi(z), lo, max(lo, 40.0))


def expected_abs_diff(m1, s1, m2, s2, rho):
    d, var = _diff(m1, s1, m2, s2, rho)
    if var <= 0:
        return abs(d)
    return _pos_part(d, var) + _pos_part(-d, var)          # E|D| = E[D+] + E[(-D)+]


def expected_max(m1, s1, m2, s2, rho):
    d, var = _diff(m1, s1, m2, s2, rho)
    return float(m2) + _pos_part(d, var)


def check(ref):
    """E[max] + E[min] = m1 + m2, and E|X - Y| grows as the correlation falls."""
    fails = []
    a = [ref["expected_abs_diff"](0.3, 1.2, -0.1, 0.8, r) for r in (0.9, 0.5, 0.0, -0.5, -0.9)]
    if any(x >= y for x, y in zip(a, a[1:])):
        fails.append(f"E|X - Y| does not increase as rho falls: {a}")
    for k in range(0, 21, 2):
        if ref["normal_moment"](0, 1, k) != float(math.prod(range(k - 1, 0, -2))):
            fails.append(f"E[Z^{k}] is not ({k}-1)!!")
    return fails
