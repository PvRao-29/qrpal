"""Least squares that survives ill-conditioning: Householder QR.

The normal equations X'X b = X'y are exact mathematics and bad arithmetic. cond(X'X) = cond(X)^2, so a design
with condition number 1e7 gives a Gram matrix with condition number 1e14, and solving with it in double
precision (16 digits) leaves about 2 correct digits.

Instead factor X = Q R with Q'Q = I and R upper triangular. Then |y - X b|^2 = |Q'y - R b|^2 + (part that does not
depend on b), so R b = Q'y: a triangular system whose condition number is cond(X), not its square.

Householder: for column k, the reflection H = I - 2 v v'/v'v with v = x - alpha e_1 (alpha = -sign(x_1) |x|)
maps the part of the column on and below the diagonal to (alpha, 0, ..., 0). Apply each reflection to the
remaining columns and to y. After p reflections the top p x p block is R and the top p entries of the
transformed y are Q'y. Reflections are exactly orthogonal up to rounding, which is why this is backward stable.

Follow-up: the Frobenius condition number |X|_F |X^+|_F. Since X'X = R'R, (X'X)^-1 = R^-1 R^-T and
trace((X'X)^-1) = |R^-1|_F^2. R^-1 comes from back-substitution, again without ever forming X'X.

Time O(n p^2), space O(n p).
"""
import math


def _qr(X, y=None):
    """Householder triangularisation of X (and of y alongside). Returns (R, first p entries of Q'y)."""
    n, p = len(X), len(X[0])
    A = [[float(v) for v in row] + [0.0 if y is None else float(y[i])] for i, row in enumerate(X)]
    for k in range(p):
        norm = math.sqrt(sum(A[i][k] ** 2 for i in range(k, n)))
        if norm == 0.0:
            continue
        alpha = -norm if A[k][k] >= 0 else norm          # opposite sign to the pivot: no cancellation in v[0]
        v = [A[i][k] for i in range(k, n)]
        v[0] -= alpha
        vv = sum(u * u for u in v)
        for j in range(k, p + 1):
            f = 2.0 * sum(v[i - k] * A[i][j] for i in range(k, n)) / vv
            for i in range(k, n):
                A[i][j] -= f * v[i - k]
    return [A[i][:p] for i in range(p)], [A[i][p] for i in range(p)]


def _back_substitute(R, c):
    p = len(R)
    b = [0.0] * p
    for i in range(p - 1, -1, -1):
        b[i] = (c[i] - sum(R[i][j] * b[j] for j in range(i + 1, p))) / R[i][i]
    return b


def lstsq(X: list, y: list) -> list:
    R, c = _qr(X, y)
    return _back_substitute(R, c)


def condition_estimate(X: list) -> float:
    R, _ = _qr(X)
    p = len(R)
    inv_sq = 0.0
    for j in range(p):                                    # column j of R^-1 solves R z = e_j
        z = _back_substitute(R, [1.0 if i == j else 0.0 for i in range(p)])
        inv_sq += sum(v * v for v in z)
    frob_sq = sum(float(v) ** 2 for row in X for v in row)
    return math.sqrt(frob_sq * inv_sq)
