"""Independent oracle for The Two Regression Lines.

- simple_ols: the raw normal equations [n, Sx; Sx, Sxx][a; b] = [Sy; Sxy] solved by Cramer's rule in exact
  fractions (the reference works with deviations from the means), R^2 from the actual residuals;
- reverse_slope and slope_from_stats: checked empirically. Build data with the given slope and R^2 (or the given
  rho and standard deviations) from orthonormal centred vectors u, v, run the regression the question asks
  about on that data, and read off the slope. 40-digit decimals.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def simple_ols(x, y):
    n = len(x)
    if max(x) == min(x):
        return None
    qx, qy = [F(v) for v in x], [F(v) for v in y]
    sx, sy = sum(qx), sum(qy)
    sxx, sxy = sum(v * v for v in qx), sum(p * q for p, q in zip(qx, qy))
    det = n * sxx - sx * sx
    a = (sy * sxx - sx * sxy) / det
    b = (n * sxy - sx * sy) / det
    rss = sum((q - a - b * p) ** 2 for p, q in zip(qx, qy))
    my = sy / n
    tss = sum((q - my) ** 2 for q in qy)
    return [float(a), float(b), 0.0 if tss == 0 else float(1 - rss / tss)]


def _uv():
    u, v = [D(-1), D(0), D(1)], [D(1), D(-2), D(1)]
    nu, nv = D(2).sqrt(), D(6).sqrt()
    return [p / nu for p in u], [q / nv for q in v]


def _slope(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    return sum((p - mx) * (q - my) for p, q in zip(x, y)) / sum((p - mx) ** 2 for p in x)


def reverse_slope(slope_yx, r_squared):
    with localcontext() as c:
        c.prec = 40
        u, v = _uv()
        b, r2 = D(repr(slope_yx)), D(repr(r_squared))
        k = D(1) if r2 == 0 else abs(b) * (1 / r2 - 1).sqrt()   # y = b u + k v has slope b and R^2 = b^2 / (b^2 + k^2)
        x = u
        y = [b * p + k * q for p, q in zip(u, v)]
        return float(_slope(y, x))                               # regress x on y


def slope_from_stats(rho, sd_x, sd_y):
    with localcontext() as c:
        c.prec = 40
        u, v = _uv()
        r, sx, sy = D(repr(rho)), D(repr(sd_x)), D(repr(sd_y))
        scale = D(2).sqrt()                                      # n - 1 = 2, so u * sqrt(2) has sample sd 1
        x = [sx * scale * p for p in u]
        y = [sy * scale * (r * p + (1 - r * r).sqrt() * q) for p, q in zip(u, v)]
        return float(_slope(x, y))
