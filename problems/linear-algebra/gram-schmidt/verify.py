"""Independent oracle for gram-schmidt: QR from Cholesky, not from orthogonalisation.

A'A = R'R with R upper triangular and a positive diagonal determines R uniquely (Cholesky of the exact Gram matrix,
square roots in 50-digit decimals); then Q = A R^-1. Linear dependence is decided by the exact rank of the Gram
matrix (entries read as the decimals they are written as). orthonormal_basis keeps a vector when it raises the
exact rank of the vectors kept so far, then returns the Q of those vectors.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _rank(vecs):
    rows = [v[:] for v in vecs]
    r = 0
    for c in range(len(rows[0]) if rows else 0):
        piv = next((i for i in range(r, len(rows)) if rows[i][c] != 0), None)
        if piv is None:
            continue
        rows[r], rows[piv] = rows[piv], rows[r]
        for i in range(len(rows)):
            if i != r and rows[i][c] != 0:
                f = rows[i][c] / rows[r][c]
                rows[i] = [a - f * b for a, b in zip(rows[i], rows[r])]
        r += 1
    return r


def _qr_cols(cols):
    n, m = len(cols), len(cols[0])
    G = [[sum(a * b for a, b in zip(cols[i], cols[j])) for j in range(n)] for i in range(n)]
    with localcontext() as c:
        c.prec = 50
        Gd = [[D(x.numerator) / D(x.denominator) for x in row] for row in G]
        R = [[D(0)] * n for _ in range(n)]
        for j in range(n):
            R[j][j] = (Gd[j][j] - sum(R[k][j] ** 2 for k in range(j))).sqrt()
            for i in range(j + 1, n):
                R[j][i] = (Gd[j][i] - sum(R[k][j] * R[k][i] for k in range(j))) / R[j][j]
        A = [[D(cols[j][i].numerator) / D(cols[j][i].denominator) for j in range(n)] for i in range(m)]
        Q = [[D(0)] * n for _ in range(m)]
        for i in range(m):                    # row i of Q solves  Q[i] R = A[i]  (forward, since R is upper)
            for j in range(n):
                Q[i][j] = (A[i][j] - sum(Q[i][k] * R[k][j] for k in range(j))) / R[j][j]
        return [[float(x) for x in row] for row in Q], [[float(x) for x in row] for row in R]


def qr(A):
    m, n = len(A), len(A[0])
    cols = [[_q(A[i][j]) for i in range(m)] for j in range(n)]
    if n > m or _rank(cols) < n:
        return None
    Q, R = _qr_cols(cols)
    return [Q, R]


def orthonormal_basis(vectors):
    kept = []
    for v in vectors:
        cand = kept + [[_q(x) for x in v]]
        if _rank(cand) > len(kept):
            kept = cand
    if not kept:
        return []
    Q, _ = _qr_cols(kept)
    return [[Q[i][j] for i in range(len(Q))] for j in range(len(kept))]
