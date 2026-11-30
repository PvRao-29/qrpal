"""Johansen's trace test for two price series (VECM with no lagged differences).

Model: dY_t = mu + Pi Y_{t-1} + eps_t for t = 1..n-1 (T = n - 1 rows), with Y_t = (y_t, x_t). Concentrating out the
constant (if any) leaves R0 = dY_t and R1 = Y_{t-1}, each demeaned over the T rows when there is a constant. With
S_ij = R_i'R_j / T, the likelihood is maximised over rank-r Pi by the eigenvalues
    lambda_1 >= lambda_2 of  M = S11^-1 S10 S00^-1 S01,
the squared canonical correlations between the changes and the lagged levels. Then
    trace(r = 0) = -T (log(1 - l1) + log(1 - l2)),   trace(r <= 1) = -T log(1 - l2),
and the cointegrating vector is the eigenvector v of M for l1 (a combination v'Y that the changes react to most);
normalised to (1, -b), b is the hedge ratio, and it is symmetric: swapping the series gives 1/b.
M is 2 x 2 and similar to a symmetric PSD matrix, so its eigenvalues are real: (tr +- sqrt(tr^2 - 4 det)) / 2,
the smaller one as det / larger to avoid cancellation. log(1 - l) via log1p.

Time O(n), space O(n).
"""
import math


def _setup(y, x, constant):
    n = len(y)
    T = n - 1
    if T < 3:
        return None
    r0 = [[y[t] - y[t - 1], x[t] - x[t - 1]] for t in range(1, n)]
    r1 = [[y[t - 1], x[t - 1]] for t in range(1, n)]
    if constant:
        for R in (r0, r1):
            m = [math.fsum(r[j] for r in R) / T for j in range(2)]
            for r in R:
                r[0] -= m[0]
                r[1] -= m[1]
    S = lambda A, B: [[math.fsum(a[i] * b[j] for a, b in zip(A, B)) / T for j in range(2)] for i in range(2)]
    s00, s01, s11 = S(r0, r0), S(r0, r1), S(r1, r1)
    d00 = s00[0][0] * s00[1][1] - s00[0][1] ** 2
    d11 = s11[0][0] * s11[1][1] - s11[0][1] ** 2
    if d00 <= 1e-14 * s00[0][0] * s00[1][1] or d11 <= 1e-14 * s11[0][0] * s11[1][1]:
        return None
    inv = lambda s, d: [[s[1][1] / d, -s[0][1] / d], [-s[1][0] / d, s[0][0] / d]]
    mul = lambda A, B: [[A[i][0] * B[0][j] + A[i][1] * B[1][j] for j in range(2)] for i in range(2)]
    s10 = [[s01[j][i] for j in range(2)] for i in range(2)]
    M = mul(mul(inv(s11, d11), s10), mul(inv(s00, d00), s01))
    tr, det = M[0][0] + M[1][1], M[0][0] * M[1][1] - M[0][1] * M[1][0]
    l1 = (tr + math.sqrt(max(tr * tr - 4 * det, 0.0))) / 2
    l2 = det / l1 if l1 > 0 else 0.0
    return T, M, l1, l2


def johansen(y, x, constant):
    s = _setup(y, x, constant)
    if s is None:
        return None
    T, M, l1, l2 = s
    return [l1, l2, -T * (math.log1p(-l1) + math.log1p(-l2)), -T * math.log1p(-l2)]


def johansen_hedge(y, x, constant):
    s = _setup(y, x, constant)
    if s is None:
        return None
    T, M, l1, l2 = s
    a = (M[0][1], l1 - M[0][0])          # both rows of (M - l1 I) v = 0 give a candidate v
    b = (l1 - M[1][1], M[1][0])
    v = a if math.hypot(*a) >= math.hypot(*b) else b
    if v[0] == 0 or abs(v[0]) <= 1e-12 * abs(v[1]):
        return None
    return -v[1] / v[0]
