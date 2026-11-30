"""OU parameters and half-life from an AR(1) fit of an evenly sampled series.

An OU process dX = kappa (mu - X) dt + sigma dW sampled every dt is exactly an AR(1):
    X_{t+dt} = mu (1 - phi) + phi X_t + eps,   phi = exp(-kappa dt).
So fit x_t = c + phi x_{t-1} by OLS (the fit-ar1 regression: n - 1 consecutive pairs, intercept) and invert:
    kappa = -ln(phi) / dt,   mu = c / (1 - phi),   half-life = ln 2 / kappa = dt ln 2 / (-ln phi),
defined for 0 < phi < 1. The common shortcut regresses the change dx_t = x_t - x_{t-1} on x_{t-1}; its slope is
lambda = phi - 1 exactly (same regression, shifted response), and it treats -lambda / dt as kappa (an Euler step),
giving half-life ~ -dt ln 2 / lambda = dt ln 2 / (1 - phi). Since -ln phi > 1 - phi, the shortcut always overstates
the half-life, by the factor -ln(phi) / (1 - phi): 1.39 at phi = 0.5, about 1 + (1 - phi)/2 near phi = 1.

Time O(n), space O(n).
"""
import math


def _fit(xs):
    if len(xs) < 3:
        return None
    u, v = xs[:-1], xs[1:]
    m = len(u)
    ub, vb = math.fsum(u) / m, math.fsum(v) / m
    suu = math.fsum((a - ub) ** 2 for a in u)
    if suu == 0:
        return None
    phi = math.fsum((a - ub) * (b - vb) for a, b in zip(u, v)) / suu
    return vb - phi * ub, phi


def ou_from_ar1(xs, dt):
    f = _fit(xs)
    if f is None or not 0 < f[1] < 1:
        return None
    c, phi = f
    kappa = -math.log(phi) / dt
    return [kappa, c / (1 - phi), math.log(2) / kappa]


def approx_half_life(xs, dt):
    f = _fit(xs)
    if f is None:
        return None
    lam = f[1] - 1
    if lam >= 0:
        return None
    return -dt * math.log(2) / lam
