"""Eigenvalue clipping of a correlation matrix (random-matrix cleaning).

A sample correlation matrix of N assets from T observations of pure noise has its eigenvalues spread over the
Marchenko-Pastur band [(1 - sqrt(N/T))^2, (1 + sqrt(N/T))^2] (variance 1 because the variables are standardised).
Eigenvalues above the upper edge lam_plus carry information; the ones at or below it are indistinguishable from
noise. Clipping keeps the first group and replaces every eigenvalue of the second group by their average:

    C = sum_i lam_i q_i q_i',   signal = {i : lam_i > lam_plus},   noise = the rest,
    lbar = mean of lam_i over noise,
    B = sum_{signal} lam_i q_i q_i' + lbar (I - sum_{signal} q_i q_i'),
    R_ij = B_ij / sqrt(B_ii B_jj).

Replacing by the average keeps trace(B) = trace(C). B depends only on the signal eigenvalues and the projector
onto their eigenspace, so neither the signs of the eigenvectors nor the basis chosen inside a repeated eigenvalue
matters (as long as no eigenvalue sits exactly on the edge). The rescaling restores the unit diagonal.

Market-mode adjustment (follow-up). The largest eigenvalue takes the share lam_max / N of the total variance,
leaving 1 - lam_max / N for the noise; the edge becomes (1 - lam_max / N)(1 + sqrt(N/T))^2.

Eigen-decomposition by cyclic Jacobi rotations. Time O(N^3) per sweep, space O(N^2).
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
    return [S[i][i] for i in range(n)], V


def _edge(n, t, sigma2=1.0):
    return sigma2 * (1.0 + math.sqrt(n / t)) ** 2


def _clip(C, edge, lam, V):
    n = len(C)
    signal = [k for k in range(n) if lam[k] > edge]
    noise = [k for k in range(n) if lam[k] <= edge]
    if not noise:
        return [[float(v) for v in row] for row in C]
    lbar = sum(lam[k] for k in noise) / len(noise)
    B = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            proj = sum(V[i][k] * V[j][k] for k in signal)
            B[i][j] = B[j][i] = sum(lam[k] * V[i][k] * V[j][k] for k in signal) + lbar * ((1.0 if i == j else 0.0) - proj)
    d = [math.sqrt(B[i][i]) for i in range(n)]
    return [[1.0 if i == j else B[i][j] / (d[i] * d[j]) for j in range(n)] for i in range(n)]


def signal_count(C, n_obs):
    lam, _ = _jacobi(C)
    edge = _edge(len(C), n_obs)
    return sum(1 for x in lam if x > edge)


def clip_correlation(C, n_obs):
    lam, V = _jacobi(C)
    return _clip(C, _edge(len(C), n_obs), lam, V)


def clip_correlation_market(C, n_obs):
    lam, V = _jacobi(C)
    n = len(C)
    return _clip(C, _edge(n, n_obs, 1.0 - max(lam) / n), lam, V)
