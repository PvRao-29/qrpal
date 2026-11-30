"""Fit an AR(1) by least squares.

Regress y_i = x_{i+1} on z_i = x_i (i = 0..n-2, so m = n - 1 pairs) with an intercept:

    phi_hat = sum (z_i - zbar)(y_i - ybar) / sum (z_i - zbar)^2
    c_hat   = ybar - phi_hat * zbar

where zbar is the mean of the first n - 1 values and ybar the mean of the last n - 1 (not the overall mean).

Residuals e_i = y_i - c_hat - phi_hat * z_i. Two parameters were fitted, so
    s^2 = sum e_i^2 / (m - 2),     se(phi_hat) = s / sqrt(sum (z_i - zbar)^2)
and the Dickey-Fuller style statistic is (phi_hat - 1) / se(phi_hat).

Time O(n), space O(n) for the two shifted copies (O(1) with index arithmetic).
"""
import math


def _fit(xs):
    """(c_hat, phi_hat, sum of squared residuals, Szz, number of pairs), or None if the slope is undefined."""
    n = len(xs)
    if n < 3:
        return None
    z, y = xs[:-1], xs[1:]
    if max(z) == min(z):
        return None
    m = n - 1
    zbar, ybar = sum(z) / m, sum(y) / m
    szz = sum((a - zbar) ** 2 for a in z)
    szy = sum((a - zbar) * (b - ybar) for a, b in zip(z, y))
    phi = szy / szz
    c = ybar - phi * zbar
    ssr = sum((b - c - phi * a) ** 2 for a, b in zip(z, y))
    return c, phi, ssr, szz, m


def fit_ar1(xs):
    f = _fit(xs)
    return None if f is None else [f[0], f[1]]


def residual_sd(xs):
    f = _fit(xs)
    if f is None or f[4] < 3:
        return None
    return math.sqrt(f[2] / (f[4] - 2))


def mean_reversion_t(xs):
    f = _fit(xs)
    if f is None or f[4] < 3:
        return None
    c, phi, ssr, szz, m = f
    se = math.sqrt(ssr / (m - 2) / szz)
    if se == 0:
        return None
    return (phi - 1) / se
