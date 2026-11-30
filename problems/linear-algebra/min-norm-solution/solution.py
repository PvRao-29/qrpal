"""Minimum-norm least squares through the eigen-decomposition of X'X, and its ridge limit.

Every least-squares solution satisfies the normal equations X'X b = X'y, but when the columns of X are dependent
X'X is singular and they have a whole family of solutions: b0 + (anything in the null space of X). The shortest
member of the family is the one with no null-space component.

Diagonalise the symmetric positive semidefinite matrix X'X = V diag(lam) V' (Jacobi rotations). In the basis of
the eigenvectors the normal equations decouple into lam_k c_k = v_k . X'y:

    lam_k > 0 :   c_k = (v_k . X'y) / lam_k
    lam_k = 0 :   v_k is a null direction of X; the equation reads 0 = 0, and the shortest choice is c_k = 0

so b = sum over the non-zero eigenvalues of c_k v_k. This is the pseudo-inverse: invert what can be inverted, send
the rest to zero. An eigenvalue below 1e-9 counts as zero.

Ridge replaces 1 / lam_k by 1 / (lam_k + penalty) in every direction, including the null ones where v_k . X'y is
zero anyway. As the penalty goes to 0 the two coincide; the gap is of the order of the penalty divided by the
smallest non-zero eigenvalue. The ridge system X'X + penalty I is positive definite and is solved by Cholesky.

Time O(m n^2 + n^3), space O(n^2).
"""
import math

TOL = 1e-9


def _jacobi(A):
    """A = V diag(lam) V' for symmetric A; the columns of V are orthonormal eigenvectors."""
    n = len(A)
    S = [[float(v) for v in row] for row in A]
    V = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for _ in range(100):
        off = sum(S[i][j] ** 2 for i in range(n) for j in range(i + 1, n))
        if off <= 1e-30 * (off + sum(S[i][i] ** 2 for i in range(n))):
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
                for k in range(n):
                    a, b = V[k][p], V[k][q]
                    V[k][p], V[k][q] = c * a - s * b, s * a + c * b
    return [S[i][i] for i in range(n)], V


def _normal_equations(X, y):
    m, n = len(X), len(X[0])
    G = [[sum(X[k][i] * X[k][j] for k in range(m)) for j in range(n)] for i in range(n)]
    g = [sum(X[k][i] * y[k] for k in range(m)) for i in range(n)]
    return G, g


def min_norm_lstsq(X, y):
    n = len(X[0])
    G, g = _normal_equations(X, y)
    lam, V = _jacobi(G)
    b = [0.0] * n
    for k in range(n):
        if lam[k] > TOL:
            c = sum(V[i][k] * g[i] for i in range(n)) / lam[k]
            for i in range(n):
                b[i] += c * V[i][k]
    return b


def _ridge(X, y, lam):
    """Solve (X'X + lam I) b = X'y by Cholesky."""
    n = len(X[0])
    G, g = _normal_equations(X, y)
    for i in range(n):
        G[i][i] += lam
    L = [[0.0] * n for _ in range(n)]
    for j in range(n):
        L[j][j] = math.sqrt(G[j][j] - sum(L[j][k] ** 2 for k in range(j)))
        for i in range(j + 1, n):
            L[i][j] = (G[i][j] - sum(L[i][k] * L[j][k] for k in range(j))) / L[j][j]
    z = [0.0] * n
    for i in range(n):
        z[i] = (g[i] - sum(L[i][k] * z[k] for k in range(i))) / L[i][i]
    b = [0.0] * n
    for i in range(n - 1, -1, -1):
        b[i] = (z[i] - sum(L[k][i] * b[k] for k in range(i + 1, n))) / L[i][i]
    return b


def ridge_limit_gap(X, y, lam) -> float:
    r, b = _ridge(X, y, lam), min_norm_lstsq(X, y)
    return math.sqrt(sum((u - v) ** 2 for u, v in zip(r, b)))
