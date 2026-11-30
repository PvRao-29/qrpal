"""Independent oracle for ridge, in exact fractions (inputs read as the decimals they are written as).

- coefficients: Cramer's rule on (X'X + lam I) b = X'y, determinants by fraction-free elimination;
- degrees of freedom: the trace of the hat matrix X (X'X + lam I)^-1 X', summed row by row as
  x_i' (X'X + lam I)^-1 x_i with each term from its own exact solve.
"""
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _det(M):
    M = [r[:] for r in M]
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


def _G(X, lam):
    p = len(X[0])
    Xq = [[_q(v) for v in r] for r in X]
    return [[sum(r[i] * r[j] for r in Xq) + (_q(lam) if i == j else 0) for j in range(p)] for i in range(p)], Xq


def _cramer(G, b):
    d = _det(G)
    return [_det([row[:j] + [b[i]] + row[j + 1:] for i, row in enumerate(G)]) / d for j in range(len(G))]


def ridge(X, y, lam):
    G, Xq = _G(X, lam)
    b = [sum(r[j] * _q(v) for r, v in zip(Xq, y)) for j in range(len(G))]
    return [float(v) for v in _cramer(G, b)]


def ridge_df(X, lam):
    G, Xq = _G(X, lam)
    return float(sum(sum(a * b for a, b in zip(r, _cramer(G, r))) for r in Xq))


def covers(t):
    return len(t["args"][0]) <= 300 and len(t["args"][0][0]) <= 8
