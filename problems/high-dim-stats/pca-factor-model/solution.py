"""A statistical factor model from PCA, and its inverse and log-determinant by Woodbury.

Model. S = sum_i lam_i q_i q_i' (lam_1 >= ... >= lam_N). Keep the top k components as factors,
    B = Q_k Lam_k Q_k'      (Q_k = [q_1 .. q_k], Lam_k = diag(lam_1 .. lam_k)),
and model what is left as independent specific risk: D = diag(S - B), D_ii = S_ii - sum_{i<=k} lam_i q_ji^2.
The factor covariance is F = B + D. It reproduces every variance (diag F = diag S) and replaces the off-diagonal
part of the residual S - B by zero. B is a function of S alone as long as lam_k > lam_{k+1}: it is S times the
projector onto the top-k eigenspace, whatever eigenvectors are chosen inside a repeated eigenvalue.

Inverse (Woodbury). With U = Q_k, C = Lam_k:
    (D + U C U')^-1 = D^-1 - D^-1 U (C^-1 + U' D^-1 U)^-1 U' D^-1,
a k x k solve instead of an N x N one: O(N k^2 + k^3) after the eigen-decomposition, which is what makes
factor models usable for thousands of assets.

Log-determinant (matrix determinant lemma).
    log det(D + U C U') = log det D + log det C + log det(C^-1 + U' D^-1 U).

Both need D_ii > 0: a specific variance of zero (an asset that is exactly a combination of the factors) makes F
singular; we return None when some D_ii <= 1e-12 * max_i S_ii.

Eigen-decomposition by cyclic Jacobi rotations: O(N^3) per sweep. Space O(N^2).
"""
import math


def _jacobi(A):
    n = len(A)
    S = [[float(v) for v in row] for row in A]
    V = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for _ in range(100):
        off = sum(S[i][j] ** 2 for i in range(n) for j in range(i + 1, n))
        if off == 0 or off <= 1e-32 * sum(S[i][i] ** 2 for i in range(n)):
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
    order = sorted(range(n), key=lambda i: -S[i][i])
    return [S[i][i] for i in order], [[V[r][i] for i in order] for r in range(n)]


def _model(S, k):
    n = len(S)
    lam, V = _jacobi(S)
    U = [[V[r][i] for i in range(k)] for r in range(n)]          # n x k
    lam = lam[:k]
    B = [[sum(lam[a] * U[i][a] * U[j][a] for a in range(k)) for j in range(n)] for i in range(n)]
    D = [S[i][i] - B[i][i] for i in range(n)]
    return lam, U, B, D


def pca_factor_cov(S, k):
    n = len(S)
    _, _, B, D = _model(S, k)
    return [[B[i][j] + (D[i] if i == j else 0.0) for j in range(n)] for i in range(n)]


def _singular(S, D):
    return min(D) <= 1e-12 * max(S[i][i] for i in range(len(S)))


def _cholesky(M):
    n = len(M)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = M[i][j] - sum(L[i][t] * L[j][t] for t in range(j))
            L[i][j] = math.sqrt(s) if i == j else s / L[j][j]
    return L


def _inner(lam, U, D):
    """M = C^-1 + U' D^-1 U (k x k, symmetric positive definite) and its Cholesky factor."""
    n, k = len(U), len(lam)
    M = [[(1.0 / lam[a] if a == b else 0.0) + sum(U[i][a] * U[i][b] / D[i] for i in range(n)) for b in range(k)] for a in range(k)]
    return M, _cholesky(M)


def pca_factor_precision(S, k):
    n = len(S)
    lam, U, _, D = _model(S, k)
    if _singular(S, D):
        return None
    out = [[(1.0 / D[i] if i == j else 0.0) for j in range(n)] for i in range(n)]
    if k == 0:
        return out
    _, L = _inner(lam, U, D)
    # W = L^-1 (U' D^-1), so that D^-1 U M^-1 U' D^-1 = W' W
    G = [[U[i][a] / D[i] for i in range(n)] for a in range(k)]          # k x n
    W = []
    for a in range(k):
        W.append([(G[a][i] - sum(L[a][b] * W[b][i] for b in range(a))) / L[a][a] for i in range(n)])
    for i in range(n):
        for j in range(n):
            out[i][j] -= sum(W[a][i] * W[a][j] for a in range(k))
    return out


def pca_factor_logdet(S, k):
    lam, U, _, D = _model(S, k)
    if _singular(S, D):
        return None
    total = sum(math.log(d) for d in D)
    if k:
        _, L = _inner(lam, U, D)
        total += sum(math.log(x) for x in lam) + 2 * sum(math.log(L[a][a]) for a in range(k))
    return total
