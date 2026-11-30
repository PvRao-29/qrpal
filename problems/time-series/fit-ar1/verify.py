"""Independent oracle for fit-ar1: the raw normal equations by Cramer's rule, in exact fractions.

On the pairs (x_{t-1}, x_t): [m, Sz; Sz, Szz][c; phi] = [Sy; Szy] from raw sums (not deviations). Residuals and
their sum of squares are exact; s and the t-statistic use 40-digit square roots. A perfect fit (zero residuals) has a
zero standard error, so the t-statistic is undefined (None), as in the reference.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _fit(xs):
    n = len(xs)
    if n < 3:
        return None
    z, y = [F(v) for v in xs[:-1]], [F(v) for v in xs[1:]]
    if max(z) == min(z):
        return None
    m = n - 1
    sz, sy = sum(z), sum(y)
    szz, szy = sum(a * a for a in z), sum(a * b for a, b in zip(z, y))
    det = m * szz - sz * sz
    c = (sy * szz - sz * szy) / det
    phi = (m * szy - sz * sy) / det
    ssr = sum((b - c - phi * a) ** 2 for a, b in zip(z, y))
    dev = szz - sz * sz / m                       # sum of squared deviations of the regressor
    return c, phi, ssr, dev, m


def _sqrt(fr):
    with localcontext() as ctx:
        ctx.prec = 40
        return D(fr.numerator).sqrt() / D(fr.denominator).sqrt()


def fit_ar1(xs):
    f = _fit(xs)
    return None if f is None else [float(f[0]), float(f[1])]


def residual_sd(xs):
    f = _fit(xs)
    if f is None or f[4] < 3:
        return None
    return float(_sqrt(f[2] / (f[4] - 2)))


def mean_reversion_t(xs):
    f = _fit(xs)
    if f is None or f[4] < 3:
        return None
    c, phi, ssr, dev, m = f
    if ssr == 0:
        return None
    with localcontext() as ctx:
        ctx.prec = 40
        se = _sqrt(ssr / (m - 2) / dev)
        return float(D((phi - 1).numerator) / D((phi - 1).denominator) / se)
