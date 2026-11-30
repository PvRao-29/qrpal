"""Neutralising an alpha against factor exposures, and the factor-neutral mean-variance portfolio.

neutralise: the residual of the OLS regression of alpha on the exposure columns (no intercept unless a column of
ones is given), h = a - B (B'B)^-1 B'a. It is the closest vector to a (in plain Euclidean distance) with B'h = 0:
the projection onto the orthogonal complement of the exposures. Normal equations, Gaussian elimination with partial
pivoting; a pivot below 1e-12 of the largest diagonal entry of B'B means the exposures are collinear (None).

neutral_mv_portfolio: maximise h'a - h'Dh / 2 subject to B'h = 0, with D = diag(idiosyncratic variances).
The Lagrangian gives D h = a - B lam, so h = D^-1 (a - B lam), and B'h = 0 fixes
    lam = (B' D^-1 B)^-1 B' D^-1 a:
the weighted (1/d_i) regression of a on B. Note the weights: neutralising a by OLS and then dividing by d does not
give a neutral portfolio unless all d_i are equal.

Time O(N K^2 + K^3), space O(N K).
"""
import math


def _solve(a, b):
    k = len(a)
    m = [row[:] + [v] for row, v in zip(a, b)]
    scale = max(abs(a[i][i]) for i in range(k)) or 1.0
    for c in range(k):
        p = max(range(c, k), key=lambda r: abs(m[r][c]))
        if abs(m[p][c]) <= 1e-12 * scale:
            return None
        m[c], m[p] = m[p], m[c]
        for r in range(c + 1, k):
            f = m[r][c] / m[c][c]
            for j in range(c, k + 1):
                m[r][j] -= f * m[c][j]
    x = [0.0] * k
    for c in range(k - 1, -1, -1):
        x[c] = (m[c][k] - math.fsum(m[c][j] * x[j] for j in range(c + 1, k))) / m[c][c]
    return x


def _wls_residual(alpha, B, w):
    K = len(B[0])
    xtx = [[math.fsum(wi * row[i] * row[j] for row, wi in zip(B, w)) for j in range(K)] for i in range(K)]
    xty = [math.fsum(wi * row[i] * a for row, a, wi in zip(B, alpha, w)) for i in range(K)]
    lam = _solve(xtx, xty)
    if lam is None:
        return None
    return [a - math.fsum(l * x for l, x in zip(lam, row)) for a, row in zip(alpha, B)]


def neutralise(alpha, exposures):
    if not exposures or not exposures[0]:
        return [float(a) for a in alpha]
    return _wls_residual(alpha, exposures, [1.0] * len(alpha))


def neutral_mv_portfolio(alpha, exposures, idio_var):
    if not exposures or not exposures[0]:
        return [a / d for a, d in zip(alpha, idio_var)]
    r = _wls_residual(alpha, exposures, [1 / d for d in idio_var])
    if r is None:
        return None
    return [x / d for x, d in zip(r, idio_var)]
