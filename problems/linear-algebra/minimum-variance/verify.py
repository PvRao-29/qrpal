"""Independent oracle for minimum-variance, exact.

Positive definiteness by Sylvester's criterion (leading principal minors > 0, exact; the tests are clear-cut).
- min variance: the bordered KKT system [2 Sigma, 1; 1', 0] [w; lam] = [0; 1], solved exactly (no Sigma^-1 1);
- efficient: the same with two multipliers, [2 Sigma, 1, mu; 1', 0, 0; mu', 0, 0] [w; lam; gam] = [0; 1; target];
- tangency: Sigma z = mu solved by Cramer's rule, normalised to sum 1; None when the sum is below 1e-9 in size.
Entries are read as the decimals they are written as.
"""
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _det(M):
    n = len(M)
    if n == 0:
        return F(1)
    M = [row[:] for row in M]
    sign, prev = 1, F(1)
    for k in range(n - 1):
        if M[k][k] == 0:
            sw = next((r for r in range(k + 1, n) if M[r][k] != 0), None)
            if sw is None:
                return F(0)
            M[k], M[sw] = M[sw], M[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) / prev
        prev = M[k][k]
    return sign * M[n - 1][n - 1]


def _pd(S):
    return all(_det([row[:k] for row in S[:k]]) > 0 for k in range(1, len(S) + 1))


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


def _S(cov):
    return [[_q(v) for v in row] for row in cov]


def min_variance_weights(cov):
    S = _S(cov)
    if not _pd(S):
        return None
    n = len(S)
    K = [[2 * S[i][j] for j in range(n)] + [F(1)] for i in range(n)] + [[F(1)] * n + [F(0)]]
    return [float(x) for x in _solve(K, [F(0)] * n + [F(1)])[:n]]


def efficient_weights(cov, mu, target):
    S = _S(cov)
    if not _pd(S) or max(mu) - min(mu) < 1e-12:
        return None
    n, m = len(S), [_q(v) for v in mu]
    K = [[2 * S[i][j] for j in range(n)] + [F(1), m[i]] for i in range(n)]
    K += [[F(1)] * n + [F(0), F(0)], m + [F(0), F(0)]]
    return [float(x) for x in _solve(K, [F(0)] * n + [F(1), _q(target)])[:n]]


def tangency_weights(cov, mu):
    S = _S(cov)
    if not _pd(S):
        return None
    m, d = [_q(v) for v in mu], _det(S)
    z = [_det([row[:j] + [m[i]] + row[j + 1:] for i, row in enumerate(S)]) / d for j in range(len(S))]
    total = sum(z)
    if abs(total) < F(1, 10 ** 9):
        return None
    return [float(v / total) for v in z]
