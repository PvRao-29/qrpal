"""LP duality and complementary slackness.

Part 1: a tableau simplex in exact fractions. b >= 0 makes the slack basis feasible, so it starts at x = 0. Bland's
rule (smallest index enters; ratio-test ties go to the smallest basic index) prevents cycling. If an entering column
has no positive entry the objective is unbounded.

Part 2: for feasible x and dual feasible y, c.x <= y.A x <= b.y (weak duality), with equality iff
    y_i (b_i - A_i x) = 0  for every i     and     x_j ((A^T y)_j - c_j) = 0  for every j.
So y_i = 0 on slack rows and (A^T y)_j = c_j for x_j > 0. At a nondegenerate vertex the number of tight rows equals
the number of positive x_j, and these equations are a square nonsingular system: y is unique. x is optimal iff that
y is dual feasible (y >= 0, A^T y >= c).

Time: simplex pivots O(m n) each; the certificate is one k x k solve, O(k^3) with k <= min(m, n). Space O(m n).
"""
from fractions import Fraction

EPS = 1e-9


def _q(v):
    return Fraction(repr(v)) if isinstance(v, float) else Fraction(v)


def lp_max(c, A, b):
    m, n = len(A), len(c)
    T = [[_q(a) for a in A[i]] + [Fraction(int(i == k)) for k in range(m)] + [_q(b[i])] for i in range(m)]
    obj = [-_q(v) for v in c] + [Fraction(0)] * (m + 1)
    basis = [n + i for i in range(m)]
    while True:
        e = next((j for j in range(n + m) if obj[j] < 0), None)
        if e is None:
            return float(obj[-1])
        best = None
        for i in range(m):
            if T[i][e] > 0:
                r = T[i][-1] / T[i][e]
                if best is None or r < best[0] or (r == best[0] and basis[i] < basis[best[1]]):
                    best = (r, i)
        if best is None:
            return None
        r = best[1]
        T[r] = [v / T[r][e] for v in T[r]]
        for i in range(m):
            if i != r and T[i][e] != 0:
                f = T[i][e]
                T[i] = [a - f * p for a, p in zip(T[i], T[r])]
        f = obj[e]
        obj = [a - f * p for a, p in zip(obj, T[r])]
        basis[r] = e


def _solve(M, rhs):
    k = len(M)
    a = [list(r) + [v] for r, v in zip(M, rhs)]
    for i in range(k):
        p = next(r for r in range(i, k) if a[r][i] != 0)
        a[i], a[p] = a[p], a[i]
        for r in range(k):
            if r != i and a[r][i] != 0:
                f = a[r][i] / a[i][i]
                a[r] = [u - f * w for u, w in zip(a[r], a[i])]
    return [a[i][k] / a[i][i] for i in range(k)]


def dual_certificate(c, A, b, x):
    m, n = len(A), len(c)
    if any(v < -EPS for v in x):
        return None
    ax = [sum(A[i][j] * x[j] for j in range(n)) for i in range(m)]
    if any(ax[i] > b[i] + EPS for i in range(m)):
        return None
    tight = [i for i in range(m) if abs(ax[i] - b[i]) <= EPS]
    pos = [j for j in range(n) if x[j] > EPS]
    Aq, cq = [[_q(v) for v in row] for row in A], [_q(v) for v in c]
    y = [Fraction(0)] * m
    if tight:
        sol = _solve([[Aq[i][j] for i in tight] for j in pos], [cq[j] for j in pos])
        for i, v in zip(tight, sol):
            y[i] = v
    if any(v < 0 for v in y) or any(sum(Aq[i][j] * y[i] for i in range(m)) < cq[j] for j in range(n)):
        return None
    return [float(v) for v in y]
