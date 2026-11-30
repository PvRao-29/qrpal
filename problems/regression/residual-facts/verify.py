"""Independent oracle for What the Residuals Must Satisfy, in exact fractions.

- residuals: y minus its orthogonal projection onto span{1, x}, with x orthogonalised against 1 by Gram-Schmidt;
- the no-intercept slope: RSS(b) = sum (y - b x)^2 is a quadratic in b; evaluate it exactly at b = 0, 1, 2 and
  take the vertex (no sum x y / sum x^2);
- the two sums from the residuals of that fit, added up directly.
"""
from fractions import Fraction as F


def residuals(x, y):
    if max(x) == min(x):
        return None
    n = len(x)
    qx, qy = [F(v) for v in x], [F(v) for v in y]
    one = [F(1)] * n
    dot = lambda p, q: sum(a * b for a, b in zip(p, q))
    xt = [a - dot(qx, one) / n * b for a, b in zip(qx, one)]         # x with its component along 1 removed
    fit = [dot(qy, one) / n * b + dot(qy, xt) / dot(xt, xt) * a for a, b in zip(xt, one)]
    return [float(a - b) for a, b in zip(qy, fit)]


def _slope0(x, y):
    qx, qy = [F(v) for v in x], [F(v) for v in y]
    rss = lambda b: sum((q - b * p) ** 2 for p, q in zip(qx, qy))
    r0, r1, r2 = rss(F(0)), rss(F(1)), rss(F(2))
    curv = (r2 - 2 * r1 + r0) / 2
    if curv == 0:
        return None
    return -(r1 - r0 - curv) / (2 * curv), qx, qy


def slope_through_origin(x, y):
    s = _slope0(x, y)
    return None if s is None else float(s[0])


def residual_checks(x, y):
    s = _slope0(x, y)
    if s is None:
        return None
    b, qx, qy = s
    e = [q - b * p for p, q in zip(qx, qy)]
    return [float(sum(e)), float(sum(p * r for p, r in zip(qx, e)))]
