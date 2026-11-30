"""Marchenko-Pastur: the spectrum of a sample covariance matrix of pure noise.

Setting. T observations of N independent variables, each with variance sigma2, and S = X'X / T. As N, T grow
with N / T -> y, the histogram of the N eigenvalues of S converges to the Marchenko-Pastur law: a continuous part
on [a, b], a = sigma2 (1 - sqrt y)^2, b = sigma2 (1 + sqrt y)^2, with density

    f(x) = sqrt((b - x)(x - a)) / (2 pi sigma2 y x),

and, when y > 1, an atom of mass 1 - 1/y at zero (S has rank T < N). The continuous part has mass min(1, 1/y).

Fraction above a threshold t in (a, b). Put m = (a + b)/2 = sigma2 (1 + y), h = (b - a)/2 = 2 sigma2 sqrt y and
x = m + h cos u, u in [0, pi]. Then sqrt((b - x)(x - a)) = h sin u and dx = -h sin u du, so

    mass above t = 1/(2 pi sigma2 y) * int_0^psi h^2 sin^2 u / (m + h cos u) du,      cos psi = (t - m)/h.

Write h^2 sin^2 u = h^2 - (x - m)^2 with x = m + h cos u; dividing by x gives -ab/x + m - h cos u (m^2 - h^2 = ab),
and int_0^psi du / (m + h cos u) = (2 / sqrt(ab)) arctan(sqrt(a/b) tan(psi/2)). Hence

    mass above t = [m psi - h sin psi - 2 sqrt(ab) arctan(sqrt(a/b) tan(psi/2))] / (2 pi sigma2 y).

At psi = pi this is (m - sqrt(ab)) / (2 sigma2 y) = min(1, 1/y), as it should be. When y = 1, a = 0 and the arctan
term vanishes.

Quantile. The mass above t falls strictly from min(1, 1/y) at t = a to 0 at t = b; invert it by bisection on t.

Time O(1) for the edges and the fraction, O(log(1/eps)) for the quantile. Space O(1).
"""
import math


def mp_edges(ratio, sigma2):
    r = math.sqrt(ratio)
    return [sigma2 * (1.0 - r) ** 2, sigma2 * (1.0 + r) ** 2]


def _mass(ratio):
    return 1.0 if ratio <= 1 else 1.0 / ratio


def mp_fraction_above(ratio, sigma2, threshold):
    a, b = mp_edges(ratio, sigma2)
    if threshold >= b:
        return 0.0
    if threshold <= a:
        return _mass(ratio)
    m, h = sigma2 * (1.0 + ratio), 2.0 * sigma2 * math.sqrt(ratio)
    c = max(-1.0, min(1.0, (threshold - m) / h))
    psi = math.acos(c)
    val = m * psi - h * math.sin(psi)
    if a > 0:
        val -= 2.0 * math.sqrt(a * b) * math.atan(math.sqrt(a / b) * math.tan(psi / 2.0))
    return max(0.0, val / (2.0 * math.pi * sigma2 * ratio))


def mp_quantile_above(ratio, sigma2, fraction):
    if not (0.0 < fraction < _mass(ratio)):
        return None
    lo, hi = mp_edges(ratio, sigma2)
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mid <= lo or mid >= hi:
            break
        if mp_fraction_above(ratio, sigma2, mid) > fraction:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)
