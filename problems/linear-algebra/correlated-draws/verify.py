"""Independent oracle for correlated-draws.

- L from an exact LDL' decomposition of the covariance (fractions), scaled by sqrt(D) in 50-digit decimals;
  correlate = L z, whiten = L^-1 x by forward substitution at 50 digits;
- mahalanobis without any factorisation: solve cov w = x - mu exactly (Gauss-Jordan in fractions) and take
  sqrt((x - mu) . w).
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _d(fr):
    return D(fr.numerator) / D(fr.denominator)


def _L(cov):
    n = len(cov)
    M = [[_q(v) for v in row] for row in cov]
    L1 = [[F(int(i == j)) for j in range(n)] for i in range(n)]
    Dg = [F(0)] * n
    for j in range(n):
        Dg[j] = M[j][j] - sum(L1[j][k] ** 2 * Dg[k] for k in range(j))
        for i in range(j + 1, n):
            L1[i][j] = (M[i][j] - sum(L1[i][k] * L1[j][k] * Dg[k] for k in range(j))) / Dg[j]
    s = [_d(d).sqrt() for d in Dg]
    return [[_d(L1[i][j]) * s[j] for j in range(n)] for i in range(n)]


def correlate(cov, z):
    with localcontext() as c:
        c.prec = 50
        L = _L(cov)
        Z = [D(repr(float(v))) for v in z]
        return [float(sum(L[i][k] * Z[k] for k in range(i + 1))) for i in range(len(Z))]


def whiten(cov, x):
    with localcontext() as c:
        c.prec = 50
        L = _L(cov)
        X = [D(repr(float(v))) for v in x]
        y = []
        for i in range(len(X)):
            y.append((X[i] - sum(L[i][k] * y[k] for k in range(i))) / L[i][i])
        return [float(v) for v in y]


def mahalanobis(x, mu, cov):
    n = len(x)
    r = [_q(a) - _q(b) for a, b in zip(x, mu)]
    M = [[_q(v) for v in cov[i]] + [r[i]] for i in range(n)]
    for col in range(n):
        piv = next(i for i in range(col, n) if M[i][col] != 0)
        M[col], M[piv] = M[piv], M[col]
        inv = 1 / M[col][col]
        M[col] = [v * inv for v in M[col]]
        for i in range(n):
            if i != col and M[i][col] != 0:
                f = M[i][col]
                M[i] = [a - f * b for a, b in zip(M[i], M[col])]
    d2 = sum(r[i] * M[i][n] for i in range(n))
    with localcontext() as c:
        c.prec = 40
        return float(_d(d2).sqrt())
