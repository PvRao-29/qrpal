"""Independent oracle for The Variable You Left Out.

The population questions are answered on a concrete finite population (equally weighted points) built to have
exactly the stated moments, then fitted by least squares through the normal equations; no bias formula.
- short_slope: x1 = s1 u, x2 = s2 (rho u + sqrt(1 - rho^2) v), y = b1 x1 + b2 x2 + 0.7 w, with u, v, w orthonormal
  and centred (4 points), and the short regression of y on x1 with an intercept;
- attenuated_slope: x = sqrt(var_x) u, noise = sqrt(var_noise) v (independent: orthogonal), y = beta x + 0.3 w,
  regressed on x + noise;
- partial_slope: the full multiple regression with an intercept, solved exactly in fractions.
40-digit decimals for the populations.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _basis():
    raw = [[1, 1, -1, -1], [1, -1, 1, -1], [1, -1, -1, 1]]          # orthogonal, centred, length 4
    return [[D(v) / 2 for v in r] for r in raw]                       # norm 1


def _simple(x, y):
    """Least squares of y on [1, x] by Cramer's rule: the slope."""
    n = len(x)
    sx, sy, sxx, sxy = sum(x), sum(y), sum(a * a for a in x), sum(a * b for a, b in zip(x, y))
    return (n * sxy - sx * sy) / (n * sxx - sx * sx)


def short_slope(b1, b2, rho, s1, s2):
    with localcontext() as c:
        c.prec = 40
        u, v, w = _basis()
        b1, b2, rho, s1, s2 = (D(repr(t)) for t in (b1, b2, rho, s1, s2))
        x1 = [s1 * a for a in u]
        x2 = [s2 * (rho * a + (1 - rho * rho).sqrt() * b) for a, b in zip(u, v)]
        y = [b1 * a + b2 * b + D("0.7") * e for a, b, e in zip(x1, x2, w)]
        return float(_simple(x1, y))


def attenuated_slope(beta, var_x, var_noise):
    with localcontext() as c:
        c.prec = 40
        u, v, w = _basis()
        beta, vx, vn = (D(repr(t)) for t in (beta, var_x, var_noise))
        x = [vx.sqrt() * a for a in u]
        xt = [a + vn.sqrt() * b for a, b in zip(x, v)]
        y = [beta * a + D("0.3") * e for a, e in zip(x, w)]
        return float(_simple(xt, y))


def partial_slope(X, y, j):
    n, k = len(y), len(X[0])
    cols = [[F(1)] * n] + [[F(row[c]) for row in X] for c in range(k)]
    p = len(cols)
    aug = [[sum(a * b for a, b in zip(cols[r], cols[s])) for s in range(p)] + [sum(a * F(b) for a, b in zip(cols[r], y))]
           for r in range(p)]
    for c in range(p):
        piv = next(r for r in range(c, p) if aug[r][c] != 0)
        aug[c], aug[piv] = aug[piv], aug[c]
        for r in range(p):
            if r != c and aug[r][c] != 0:
                f = aug[r][c] / aug[c][c]
                aug[r] = [x - f * z for x, z in zip(aug[r], aug[c])]
    return float(aug[j + 1][p] / aug[j + 1][j + 1])
