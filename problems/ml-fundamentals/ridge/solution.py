"""Ridge regression.

Setting the gradient of ||y - X b||^2 + lam ||b||^2 to zero gives the penalised normal equations

    (X'X + lam I) b = X'y.

X'X is positive semidefinite, so for lam > 0 the matrix on the left is positive definite: the system always
has exactly one solution, even with collinear columns or more columns than rows.

Effective degrees of freedom. The fitted values are yhat = H y with H = X (X'X + lam I)^-1 X', and

    df(lam) = trace(H) = trace((X'X + lam I)^-1 X'X) = sum_j d_j^2 / (d_j^2 + lam),

where the d_j are the singular values of X. No decomposition is needed: solve (X'X + lam I) Z = X'X and add
up the diagonal of Z.

Time O(n p^2 + p^3), space O(p^2).
"""


def _gram(X):
    p = len(X[0])
    return [[sum(row[i] * row[j] for row in X) for j in range(p)] for i in range(p)]


def _solve(A, B):
    """Solve A Z = B by Gaussian elimination with partial pivoting. B is a list of rows (one column per
    right-hand side); returns Z in the same shape."""
    p = len(A)
    M = [list(A[i]) + list(B[i]) for i in range(p)]
    for c in range(p):
        piv = max(range(c, p), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(c + 1, p):
            f = M[r][c] / M[c][c]
            if f:
                for k in range(c, len(M[r])):
                    M[r][k] -= f * M[c][k]
    Z = [[0.0] * len(B[0]) for _ in range(p)]
    for r in range(p - 1, -1, -1):
        for k in range(len(B[0])):
            s = M[r][p + k] - sum(M[r][j] * Z[j][k] for j in range(r + 1, p))
            Z[r][k] = s / M[r][r]
    return Z


def _penalised(X, lam):
    A = _gram(X)
    for j in range(len(A)):
        A[j][j] += lam
    return A


def ridge(X: list, y: list, lam: float) -> list:
    p = len(X[0])
    xty = [[sum(row[j] * yi for row, yi in zip(X, y))] for j in range(p)]
    return [z[0] for z in _solve(_penalised(X, lam), xty)]


def ridge_df(X: list, lam: float) -> float:
    Z = _solve(_penalised(X, lam), _gram(X))
    return sum(Z[j][j] for j in range(len(Z)))
