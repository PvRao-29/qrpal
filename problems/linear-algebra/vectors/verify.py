"""Independent oracle for vectors, in exact fractions (square roots at 40 digits).

- cosine as sign(u.v) sqrt((u.v)^2 / (|u|^2 |v|^2)), from exact squared quantities;
- the projection coefficient as the minimiser of the exact quadratic |y - c a|^2 (its vertex, read from three
  evaluations), not the formula a.y / a.a.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _sqrt(fr):
    with localcontext() as c:
        c.prec = 40
        return D(fr.numerator).sqrt() / D(fr.denominator).sqrt()


def dot(u, v):
    r = sum(F(a) * F(b) for a, b in zip(u, v))
    return int(r) if r.denominator == 1 and all(isinstance(x, int) for x in u + v) else float(r)


def norm(u):
    return float(_sqrt(sum(F(a) ** 2 for a in u)))


def cosine(u, v):
    uu, vv = sum(F(a) ** 2 for a in u), sum(F(b) ** 2 for b in v)
    if uu == 0 or vv == 0:
        return None
    uv = sum(F(a) * F(b) for a, b in zip(u, v))
    mag = float(_sqrt(uv * uv / (uu * vv)))
    return mag if uv >= 0 else -mag


def _coef(y, a):
    Y, A = [F(x) for x in y], [F(x) for x in a]
    q = lambda c: sum((yi - c * ai) ** 2 for yi, ai in zip(Y, A))
    q0, q1, q2 = q(F(0)), q(F(1)), q(F(2))
    curv = (q2 - 2 * q1 + q0) / 2
    if curv == 0:
        return None, Y, A
    return -(q1 - q0 - curv) / (2 * curv), Y, A


def project_onto(y, a):
    c, Y, A = _coef(y, a)
    return None if c is None else [float(c * ai) for ai in A]


def orthogonal_part(y, a):
    c, Y, A = _coef(y, a)
    return None if c is None else [float(yi - c * ai) for yi, ai in zip(Y, A)]
