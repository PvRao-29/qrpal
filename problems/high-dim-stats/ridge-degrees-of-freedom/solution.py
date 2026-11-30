"""Effective degrees of freedom of ridge regression, and the penalty that buys a given number of them.

Write X = U diag(d) V' (thin SVD). Ridge fitted values are y_hat = X (X'X + lam I)^-1 X' y = H y with

    H = U diag(d_j^2 / (d_j^2 + lam)) U',      df(lam) = trace H = sum_j d_j^2 / (d_j^2 + lam).

Each principal direction of X keeps the share d_j^2 / (d_j^2 + lam) of its least-squares fit; zero singular
values contribute nothing. df(0) is the rank r, and df falls to 0 as lam -> infinity.

Inverse. df is strictly decreasing and convex on [0, inf):
    df'(lam) = -sum d^2 / (d^2 + lam)^2 < 0,     df''(lam) = 2 sum d^2 / (d^2 + lam)^3 > 0.
Newton's method for df(lam) = target started at lam = 0 (where df > target) therefore climbs monotonically to the
root without overshooting: the tangent of a convex function lies below it. Far from the root each step roughly
doubles lam, then convergence is quadratic.

From a design matrix. The non-zero d_j^2 are the eigenvalues of X'X (p x p) or, equally, of X X' (n x n); use
the smaller one (cyclic Jacobi rotations), and count an eigenvalue as zero when it is below 1e-10 times the
largest.

Time O(r) per evaluation of df and O(r log(lam*)) for the inverse; from X, O(n p min(n, p)) to form the Gram
matrix and O(min(n, p)^3) per Jacobi sweep. Space O(min(n, p)^2).
"""
import math


def ridge_df(singular_values, lam):
    return sum(d * d / (d * d + lam) for d in singular_values if d != 0)


def _solve(s2, target):
    """lam >= 0 with sum s / (s + lam) = target, for the positive squared singular values s2."""
    r = len(s2)
    if not (0 < target <= r):
        return None
    if target == r:
        return 0.0
    lam = 0.0
    for _ in range(1000):
        f = sum(s / (s + lam) for s in s2) - target
        g = -sum(s / (s + lam) ** 2 for s in s2)
        step = -f / g
        new = lam + step
        if new <= lam or step <= 1e-15 * new:
            return new
        lam = new
    return lam


def ridge_lambda_for_df(singular_values, target):
    return _solve([d * d for d in singular_values if d != 0], target)


def _jacobi_eigenvalues(A):
    n = len(A)
    S = [row[:] for row in A]
    for _ in range(100):
        off = sum(S[i][j] ** 2 for i in range(n) for j in range(i + 1, n))
        if off <= 1e-32 * sum(S[i][i] ** 2 for i in range(n)) or off == 0:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if S[p][q] == 0.0:
                    continue
                theta = (S[q][q] - S[p][p]) / (2.0 * S[p][q])
                t = math.copysign(1.0, theta) / (abs(theta) + math.sqrt(theta * theta + 1.0))
                c = 1.0 / math.sqrt(t * t + 1.0)
                s = t * c
                for k in range(n):
                    a, b = S[k][p], S[k][q]
                    S[k][p], S[k][q] = c * a - s * b, s * a + c * b
                for k in range(n):
                    a, b = S[p][k], S[q][k]
                    S[p][k], S[q][k] = c * a - s * b, s * a + c * b
                S[p][q] = S[q][p] = 0.0
    return [S[i][i] for i in range(n)]


def ridge_lambda_for_df_design(X, target):
    n, p = len(X), len(X[0])
    if n <= p:
        G = [[sum(X[i][k] * X[j][k] for k in range(p)) for j in range(n)] for i in range(n)]
    else:
        G = [[sum(X[k][i] * X[k][j] for k in range(n)) for j in range(p)] for i in range(p)]
    ev = _jacobi_eigenvalues([[float(v) for v in row] for row in G])
    top = max(ev) if ev else 0.0
    if top <= 0:
        return None
    return _solve([e for e in ev if e > 1e-10 * top], target)
