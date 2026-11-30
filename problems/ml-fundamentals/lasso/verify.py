"""Independent oracle for lasso: minimise each one-dimensional objective by comparing its candidate minimisers.

f(b) = (1/2) sum (r_i - x_i b)^2 + lam |b| is convex and piecewise quadratic, so its minimiser is one of: b = 0, or
the stationary point of the smooth piece on either side, (sum x r - lam) / sum x^2 if that is > 0, and
(sum x r + lam) / sum x^2 if that is < 0. Evaluate f at each candidate and keep the smallest (no soft-threshold
formula). Coordinate descent recomputes the partial residual r = y - sum_{k != j} x_k b_k from scratch for every
update, in 60-digit decimals.
"""
from decimal import Decimal as D, localcontext


def _d(v):
    return D(repr(float(v)))


def _argmin(x, r, lam):
    xx = sum(a * a for a in x)
    if xx == 0:
        return D(0)
    xr = sum(a * b for a, b in zip(x, r))
    cands = [D(0)]
    if (xr - lam) / xx > 0:
        cands.append((xr - lam) / xx)
    if (xr + lam) / xx < 0:
        cands.append((xr + lam) / xx)
    f = lambda b: sum((ri - xi * b) ** 2 for xi, ri in zip(x, r)) / 2 + lam * abs(b)
    return min(cands, key=f)


def soft_threshold(z, lam):
    with localcontext() as c:
        c.prec = 60
        return float(_argmin([D(1)], [_d(z)], _d(lam))) + 0.0


def lasso_1d(x, y, lam):
    with localcontext() as c:
        c.prec = 60
        return float(_argmin([_d(v) for v in x], [_d(v) for v in y], _d(lam))) + 0.0


def lasso_cd(X, y, lam, sweeps):
    with localcontext() as c:
        c.prec = 60
        n, p = len(X), len(X[0])
        cols = [[_d(row[j]) for row in X] for j in range(p)]
        Y, L, b = [_d(v) for v in y], _d(lam), [D(0)] * p
        for _ in range(sweeps):
            for j in range(p):
                r = [Y[i] - sum(cols[k][i] * b[k] for k in range(p) if k != j) for i in range(n)]
                b[j] = _argmin(cols[j], r, L)
        return [float(v) + 0.0 for v in b]
