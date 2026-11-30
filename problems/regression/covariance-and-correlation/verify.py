"""Independent oracle for Covariance and Correlation.

- covariance by the pairwise identity cov = sum_{i<j} (x_i - x_j)(y_i - y_j) / (n (n - 1)), exact fractions,
  never forming the means; correlation from the same identity, square root at 40 digits;
- the follow-ups are checked empirically, not by the rule: build a data set with exactly the given correlation
  (x = u, y = rho u + sqrt(1 - rho^2) v for orthonormal centred u, v) or covariance (two points), apply the actual
  transformation aX + b, cY + d with arbitrary shifts, and recompute from the transformed data.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _pc(x, y):
    n = len(x)
    qx, qy = [F(v) for v in x], [F(v) for v in y]
    return sum((qx[i] - qx[j]) * (qy[i] - qy[j]) for i in range(n) for j in range(i + 1, n)) / (n * (n - 1))


def _d(fr):
    return D(fr.numerator) / D(fr.denominator)


def covariance(x, y):
    return None if len(x) < 2 else float(_pc(x, y))


def correlation(x, y):
    if len(x) < 2:
        return None
    sxx, syy = _pc(x, x), _pc(y, y)
    if sxx == 0 or syy == 0:
        return None
    with localcontext() as c:
        c.prec = 40
        return float(_d(_pc(x, y)) / (_d(sxx) * _d(syy)).sqrt())


def corr_after_affine(rho, a, c):
    if a == 0 or c == 0:
        return None
    with localcontext() as ctx:
        ctx.prec = 40
        u = [D(-1), D(0), D(1)]                       # centred, orthogonal, both of squared norm 2 and 6
        v = [D(1), D(-2), D(1)]
        nu, nv = D(2).sqrt(), D(6).sqrt()
        u, v = [x / nu for x in u], [x / nv for x in v]
        r = D(repr(rho))
        x = u
        y = [r * p + (1 - r * r).sqrt() * q for p, q in zip(u, v)]
        X = [D(repr(a)) * p + 7 for p in x]
        Y = [D(repr(c)) * q - 3 for q in y]
        mx, my = sum(X) / 3, sum(Y) / 3
        sxy = sum((p - mx) * (q - my) for p, q in zip(X, Y))
        sxx = sum((p - mx) ** 2 for p in X)
        syy = sum((q - my) ** 2 for q in Y)
        return float(sxy / (sxx * syy).sqrt())


def cov_after_affine(cov, a, c):
    x, y = [F(1), F(-1)], [F(cov) / 2, -F(cov) / 2]   # two points with sample covariance exactly cov
    X = [F(a) * p + 5 for p in x]
    Y = [F(c) * q - 11 for q in y]
    return float(_pc(X, Y))
