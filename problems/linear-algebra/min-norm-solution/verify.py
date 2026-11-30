"""Independent oracle for min-norm-solution: geometry in exact fractions, no eigen-decomposition.

1. Project y onto the column space through an exact basis of independent columns C: y_hat = C (C'C)^-1 C' y.
2. Every least-squares solution satisfies X b = y_hat; the one of least norm lies in the row space. With R an
   independent set of rows of X, write b = R' z and solve (R R') z = y_hat[R] (those equations imply the rest).
Ridge: (X'X + lam I) b = X'y solved exactly; the gap is sqrt(|b_ridge - b_min|^2) at 40 digits.
Entries are read as the decimals they are written as; the statement's rank decisions are exact.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _independent(vectors):
    """Indices of a maximal independent subset, in order."""
    basis, keep = [], []
    for idx, v in enumerate(vectors):
        w = v[:]
        for b, piv in basis:
            if w[piv] != 0:
                f = w[piv] / b[piv]
                w = [x - f * y for x, y in zip(w, b)]
        piv = next((k for k, x in enumerate(w) if x != 0), None)
        if piv is not None:
            basis.append((w, piv))
            keep.append(idx)
    return keep


def _solve(M, b):
    n = len(M)
    G = [M[i][:] + [b[i]] for i in range(n)]
    for col in range(n):
        piv = next(r for r in range(col, n) if G[r][col] != 0)
        G[col], G[piv] = G[piv], G[col]
        inv = 1 / G[col][col]
        G[col] = [x * inv for x in G[col]]
        for r in range(n):
            if r != col and G[r][col] != 0:
                f = G[r][col]
                G[r] = [x - f * y for x, y in zip(G[r], G[col])]
    return [G[i][n] for i in range(n)]


def _min_norm(X, y):
    Xq, Y = [[_q(v) for v in row] for row in X], [_q(v) for v in y]
    m, n = len(Xq), len(Xq[0])
    cols = [[Xq[i][j] for i in range(m)] for j in range(n)]
    ci = _independent(cols)
    if not ci:
        return [F(0)] * n
    C = [cols[j] for j in ci]
    G = [[sum(a * b for a, b in zip(u, v)) for v in C] for u in C]
    coef = _solve(G, [sum(a * b for a, b in zip(u, Y)) for u in C])
    y_hat = [sum(coef[k] * C[k][i] for k in range(len(C))) for i in range(m)]
    ri = _independent(Xq)
    R = [Xq[i] for i in ri]
    RR = [[sum(a * b for a, b in zip(u, v)) for v in R] for u in R]
    z = _solve(RR, [y_hat[i] for i in ri])
    return [sum(z[k] * R[k][j] for k in range(len(R))) for j in range(n)]


def min_norm_lstsq(X, y):
    return [float(v) for v in _min_norm(X, y)]


def ridge_limit_gap(X, y, lam):
    Xq, Y, L = [[_q(v) for v in row] for row in X], [_q(v) for v in y], _q(lam)
    n = len(Xq[0])
    G = [[sum(r[i] * r[j] for r in Xq) + (L if i == j else 0) for j in range(n)] for i in range(n)]
    br = _solve(G, [sum(r[i] * yy for r, yy in zip(Xq, Y)) for i in range(n)])
    bm = _min_norm(X, y)
    g2 = sum((a - b) ** 2 for a, b in zip(br, bm))
    with localcontext() as c:
        c.prec = 40
        return float(D(g2.numerator).sqrt() / D(g2.denominator).sqrt())
