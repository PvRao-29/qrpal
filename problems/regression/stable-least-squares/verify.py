"""Independent oracle for Least Squares That Survives Collinearity, in exact arithmetic (tests.py pins every
answer from its own exact solver; this is a second, different one).

- lstsq: Cramer's rule on the normal equations, b_j = det(G_j) / det(G), with G = X'X and G_j its j-th column
  replaced by X'y, every determinant by fraction-free Bareiss elimination;
- condition_estimate: tr((X'X)^-1) = sum_j 1 / RSS_j, where RSS_j is the residual sum of squares of column j
  regressed on the other columns (Frisch-Waugh); square root at 40 digits.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _det(M):
    """Bareiss elimination over fractions (exact; no division remainders)."""
    M = [row[:] for row in M]
    n, sign, prev = len(M), 1, F(1)
    for k in range(n - 1):
        if M[k][k] == 0:
            sw = next((r for r in range(k + 1, n) if M[r][k] != 0), None)
            if sw is None:
                return F(0)
            M[k], M[sw] = M[sw], M[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) / prev
        prev = M[k][k]
    return sign * M[n - 1][n - 1]


def lstsq(X, y):
    p = len(X[0])
    cols = [[F(r[j]) for r in X] for j in range(p)]
    G = [[sum(a * b for a, b in zip(cols[i], cols[j])) for j in range(p)] for i in range(p)]
    rhs = [sum(a * F(b) for a, b in zip(cols[i], y)) for i in range(p)]
    d = _det(G)
    out = []
    for j in range(p):
        Gj = [row[:j] + [rhs[i]] + row[j + 1:] for i, row in enumerate(G)]
        out.append(float(_det(Gj) / d))
    return out


def _rss(others, target):
    if not others:
        return sum(v * v for v in target)
    k = len(others)
    G = [[sum(a * b for a, b in zip(others[i], others[j])) for j in range(k)] for i in range(k)]
    rhs = [sum(a * b for a, b in zip(o, target)) for o in others]
    d = _det(G)
    beta = [_det([row[:j] + [rhs[i]] + row[j + 1:] for i, row in enumerate(G)]) / d for j in range(k)]
    return sum((t - sum(b * o[i] for b, o in zip(beta, others))) ** 2 for i, t in enumerate(target))


def condition_estimate(X):
    p = len(X[0])
    cols = [[F(r[j]) for r in X] for j in range(p)]
    fro = sum(v * v for c in cols for v in c)
    trace = sum(1 / _rss(cols[:j] + cols[j + 1:], cols[j]) for j in range(p))
    v = fro * trace
    with localcontext() as c:
        c.prec = 40
        return float((D(v.numerator) / D(v.denominator)).sqrt())
