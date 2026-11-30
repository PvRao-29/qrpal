"""Independent oracle for ridge-degrees-of-freedom: no singular values, no Newton.

- ridge_df(d, lam): build a matrix with exactly these singular values, X = Q1 diag(d) Q2', where Q1 and Q2 are
  exactly orthogonal rational matrices (Cayley transforms (I - K)(I + K)^-1 of skew-symmetric integer K), and
  compute trace(X (X'X + lam I)^-1 X') by Gauss-Jordan elimination in exact fractions. For lam = 0 the answer is
  the rank of X, found by exact elimination.
- ridge_lambda_for_df(d, target): bisection on lam of that trace, in 50-digit decimals, after bracketing.
- ridge_lambda_for_df_design(X, target): the same bisection on trace(X (X'X + lam I)^-1 X') computed from X
  itself (always the p x p system), with the rank of X found by exact elimination of X read as decimals.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _q(v):
    return F(repr(float(v)))


def _solve_many(M, B):
    """M^-1 B by Gauss-Jordan with partial pivoting (works for Fraction or Decimal)."""
    n = len(M)
    G = [list(M[i]) + list(B[i]) for i in range(n)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(G[r][col]))
        G[col], G[piv] = G[piv], G[col]
        d = G[col][col]
        G[col] = [x / d for x in G[col]]
        for r in range(n):
            if r != col and G[r][col] != 0:
                f = G[r][col]
                G[r] = [x - f * y for x, y in zip(G[r], G[col])]
    return [row[n:] for row in G]


def _rank(A):
    M = [row[:] for row in A]
    rank, rows, cols = 0, len(M), len(M[0]) if M else 0
    for c in range(cols):
        piv = next((r for r in range(rank, rows) if M[r][c] != 0), None)
        if piv is None:
            continue
        M[rank], M[piv] = M[piv], M[rank]
        for r in range(rows):
            if r != rank and M[r][c] != 0:
                f = M[r][c] / M[rank][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[rank])]
        rank += 1
    return rank


def _cayley(n, seed):
    K = [[F(0)] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            v = F(((i * 7 + j * 3 + seed) % 5) - 2, 1 + (i + j + seed) % 3)
            K[i][j], K[j][i] = v, -v
    I = [[F(int(i == j)) for j in range(n)] for i in range(n)]
    A = [[I[i][j] - K[i][j] for j in range(n)] for i in range(n)]
    B = [[I[i][j] + K[i][j] for j in range(n)] for i in range(n)]
    # Q = (I - K)(I + K)^-1 = ((I + K)^-T (I - K)^T)^T ; (I + K)^T = I - K, so solve (I - K) Q^T = (I + K)
    QT = _solve_many(A, B)
    return [[QT[j][i] for j in range(n)] for i in range(n)]


def _matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def _design_from_singular_values(d):
    n = len(d)
    Q1, Q2 = _cayley(n, 1), _cayley(n, 4)
    Dm = [[(_q(d[i]) if i == j else F(0)) for j in range(n)] for i in range(n)]
    Q2T = [[Q2[j][i] for j in range(n)] for i in range(n)]
    return _matmul(_matmul(Q1, Dm), Q2T)


def _trace_hat(X, lam):
    """trace((X'X + lam I)^-1 X'X)."""
    p = len(X[0])
    G = [[sum(r[i] * r[j] for r in X) for j in range(p)] for i in range(p)]
    M = [[G[i][j] + (lam if i == j else 0) for j in range(p)] for i in range(p)]
    S = _solve_many(M, G)
    return sum(S[i][i] for i in range(p))


def ridge_df(singular_values, lam):
    if not singular_values:
        return 0.0
    X = _design_from_singular_values(singular_values)
    if lam == 0:
        return float(_rank(X))
    return float(_trace_hat(X, _q(lam)))


def _bisect(X, target, r):
    if not (0 < target <= r):
        return None
    if target == r:
        return 0.0
    with localcontext() as c:
        c.prec = 50
        Xd = [[D(v.numerator) / D(v.denominator) if isinstance(v, F) else D(repr(float(v))) for v in row] for row in X]
        tg = D(repr(float(target)))
        hi = D(1)
        while _trace_hat(Xd, hi) > tg:
            hi *= 4
        lo = D(0)
        for _ in range(220):
            mid = (lo + hi) / 2
            if _trace_hat(Xd, mid) > tg:
                lo = mid
            else:
                hi = mid
        return float((lo + hi) / 2)


def ridge_lambda_for_df(singular_values, target):
    if not singular_values:
        return None
    X = _design_from_singular_values(singular_values)
    return _bisect(X, target, _rank(X))


def ridge_lambda_for_df_design(X, target):
    Xq = [[_q(v) for v in row] for row in X]
    return _bisect(Xq, target, _rank(Xq))
