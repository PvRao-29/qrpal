"""Combining standardised signals given their ICs and their correlation matrix.

Signals s_1..s_K have unit variance, correlation matrix S, and correlations ic_i with the next return r. A linear
combination c = w's has corr(c, r) = w'ic / sqrt(w'Sw). By Cauchy-Schwarz in the S inner product,
    max_w w'ic / sqrt(w'Sw) = sqrt(ic' S^-1 ic),  attained at w proportional to S^-1 ic
(this is the population R^2 of regressing r on the signals). Scaled so that the combined signal has unit variance,
w = S^-1 ic / sqrt(ic' S^-1 ic). Equal weights give 1'ic / sqrt(1'S1).
Inputs are consistent only if the (K+1) x (K+1) correlation matrix of (r, s) is positive semidefinite, which
(given S positive definite) means ic' S^-1 ic <= 1; otherwise there is no answer (None). Singular S (a duplicated
or redundant signal) also gives None. Solve by Gaussian elimination with partial pivoting.

Time O(K^3), space O(K^2).
"""
import math


def _solve(a, b):
    k = len(a)
    m = [list(map(float, row)) + [float(v)] for row, v in zip(a, b)]
    for c in range(k):
        p = max(range(c, k), key=lambda r: abs(m[r][c]))
        if abs(m[p][c]) <= 1e-12:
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


def _q(ics, corr):
    x = _solve(corr, ics)
    if x is None:
        return None, None
    q = math.fsum(a * b for a, b in zip(ics, x))
    if q > 1 + 1e-12:
        return None, None
    return x, q


def combined_ic(ics, corr):
    x, q = _q(ics, corr)
    return None if x is None else math.sqrt(max(q, 0.0))


def combo_weights(ics, corr):
    x, q = _q(ics, corr)
    if x is None or q <= 0:
        return None
    r = math.sqrt(q)
    return [v / r for v in x]


def equal_weight_ic(ics, corr):
    var = math.fsum(v for row in corr for v in row)
    if var <= 1e-12:
        return None
    return math.fsum(ics) / math.sqrt(var)
