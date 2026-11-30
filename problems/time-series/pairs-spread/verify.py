"""Independent oracle for pairs-spread, in exact fractions.

OLS by Cramer's rule on the raw normal equations; residuals exact; window z-scores from the exact residual mean and
sample variance with a 40-digit square root (a window with all residuals equal, including a perfect fit, has no
z-score); half-life by bisection on phi^h = 1/2; positions by the statement's table, transcribed directly.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _ols(y, x):
    n = len(x)
    if n < 2 or max(x) == min(x):
        return None
    X, Y = [F(v) for v in x], [F(v) for v in y]
    sx, sy, sxx, sxy = sum(X), sum(Y), sum(v * v for v in X), sum(u * v for u, v in zip(X, Y))
    det = n * sxx - sx * sx
    return (sy * sxx - sx * sxy) / det, (n * sxy - sx * sy) / det, X, Y


def hedge_ratio(y, x):
    f = _ols(y, x)
    return None if f is None else float(f[1])


def _spread(y, x):
    f = _ols(y, x)
    if f is None:
        return None
    a, b, X, Y = f
    return [v - a - b * u for u, v in zip(X, Y)]


def spread(y, x):
    s = _spread(y, x)
    return None if s is None else [float(v) for v in s]


def spread_half_life(y, x):
    s = _spread(y, x)
    if s is None or len(s) < 3:
        return None
    f = _ols(s[1:], s[:-1])
    if f is None:
        return None
    phi = f[1]
    if not 0 < phi < 1:
        return None
    with localcontext() as c:
        c.prec = 50
        p, lo, hi = D(phi.numerator) / D(phi.denominator), D(0), D(1)
        while p ** int(hi) > D("0.5") and hi < 10 ** 9:
            hi *= 2
        for _ in range(220):
            mid = (lo + hi) / 2
            if (mid * p.ln()).exp() > D("0.5"):
                lo = mid
            else:
                hi = mid
        return float((lo + hi) / 2)


def _z(y, x):
    f = _ols(y, x)
    if f is None:
        return None
    a, b, X, Y = f
    e = [v - a - b * u for u, v in zip(X, Y)]
    w = len(e)
    m = sum(e) / w
    var = sum((v - m) ** 2 for v in e) / (w - 1)
    if var == 0:
        return None
    with localcontext() as c:
        c.prec = 40
        num = e[-1] - m
        return D(num.numerator) / D(num.denominator) / (D(var.numerator) / D(var.denominator)).sqrt()


def rolling_hedge_signal(y, x, window, entry_z):
    ez, pos, out = D(repr(float(entry_z))), 0, []
    for t in range(len(y)):
        if t < window - 1:
            out.append(0)
            continue
        z = _z(y[t - window + 1:t + 1], x[t - window + 1:t + 1])
        if z is None:
            pos = 0
        elif z > ez:
            pos = -1
        elif z < -ez:
            pos = 1
        elif pos == 1:
            pos = 0 if z >= 0 else 1
        elif pos == -1:
            pos = 0 if z <= 0 else -1
        out.append(pos)
    return out
