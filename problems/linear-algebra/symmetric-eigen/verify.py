"""Independent oracle for symmetric-eigen: no Jacobi rotations, no eigenvectors.

- eigenvalues: Sylvester's law of inertia. The number of negative pivots in an LDL' factorisation of A - lam I equals
  the number of eigenvalues below lam. Each eigenvalue is bracketed by Gershgorin bounds and found by bisection on
  that count, in 50-digit decimals.
- repair_correlation: f(C) with f(lam) = max(lam, floor) equals floor I + (X + |X|) / 2 for X = C - floor I, and
  |X| = X sign(X), where the matrix sign function comes from Newton's iteration S <- (S + S^-1) / 2. Then rescale
  to a unit diagonal, R_ij = B_ij / sqrt(B_ii B_jj), as the statement specifies.
"""
from decimal import Decimal as D, localcontext


def _d(x):
    return D(repr(float(x)))


def _below(A, lam):
    n = len(A)
    M = [[A[i][j] - (lam if i == j else 0) for j in range(n)] for i in range(n)]
    neg = 0
    for k in range(n):
        p = M[k][k]
        if p == 0:
            p = D("1e-45")
        if p < 0:
            neg += 1
        for i in range(k + 1, n):
            f = M[i][k] / p
            for j in range(k + 1, n):
                M[i][j] -= f * M[k][j]
    return neg


def _eigs(A):
    n = len(A)
    bound = max(sum(abs(v) for v in row) for row in A) + 1
    out = []
    for k in range(n):                       # k-th smallest: the lam where the count passes k
        lo, hi = -bound, bound
        for _ in range(190):
            mid = (lo + hi) / 2
            if _below(A, mid) <= k:
                lo = mid
            else:
                hi = mid
        out.append((lo + hi) / 2)
    return sorted(out, reverse=True)


def eigenvalues(A):
    with localcontext() as c:
        c.prec = 50
        return [float(x) for x in _eigs([[_d(v) for v in row] for row in A])]


def _inv(M):
    n = len(M)
    G = [M[i][:] + [D(int(i == j)) for j in range(n)] for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(G[r][col]))
        G[col], G[piv] = G[piv], G[col]
        d = G[col][col]
        G[col] = [x / d for x in G[col]]
        for r in range(n):
            if r != col:
                f = G[r][col]
                G[r] = [x - f * y for x, y in zip(G[r], G[col])]
    return [row[n:] for row in G]


def repair_correlation(C, floor):
    with localcontext() as c:
        c.prec = 50
        n = len(C)
        fl = _d(floor)
        X = [[_d(C[i][j]) - (fl if i == j else 0) for j in range(n)] for i in range(n)]
        S = [row[:] for row in X]
        for _ in range(200):
            Si = _inv(S)
            N = [[(S[i][j] + Si[i][j]) / 2 for j in range(n)] for i in range(n)]
            diff = max(abs(N[i][j] - S[i][j]) for i in range(n) for j in range(n))
            S = N
            if diff < D("1e-40"):
                break
        absX = [[sum(X[i][k] * S[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
        B = [[(fl if i == j else 0) + (X[i][j] + absX[i][j]) / 2 for j in range(n)] for i in range(n)]
        B = [[(B[i][j] + B[j][i]) / 2 for j in range(n)] for i in range(n)]
        return [[float(B[i][j] / (B[i][i] * B[j][j]).sqrt()) for j in range(n)] for i in range(n)]


TOLERANCE = {"rtol": 1e-8, "atol": 1e-9}
