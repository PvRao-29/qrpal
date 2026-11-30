"""Independent oracle for Combining Two Estimators, in exact fractions, without the closed forms.

- best_weight: V(w) = Var(w A + (1 - w) B) is a quadratic in w. Evaluate it exactly at w = 0, 1, 2 from the
  covariance matrix, read its curvature from the second difference and its slope from the first, and take the
  vertex. Zero curvature means every weight gives the same variance: no unique minimiser.
- inverse_variance: minimise sum w_i^2 v_i subject to sum w_i = 1 by solving the Lagrangian (KKT) linear system
      [2 diag(v)  1] [w     ]   [0]
      [1'         0] [lambda] = [1]
  by Gaussian elimination.
"""
from fractions import Fraction as F


def best_weight(s1, s2, rho):
    s1, s2, rho = F(s1), F(s2), F(rho)
    cov = [[s1 * s1, rho * s1 * s2], [rho * s1 * s2, s2 * s2]]
    V = lambda w: sum(a * cov[i][j] * b for i, a in enumerate((w, 1 - w)) for j, b in enumerate((w, 1 - w)))
    v0, v1, v2 = V(F(0)), V(F(1)), V(F(2))
    curv = (v2 - 2 * v1 + v0) / 2          # V(w) = curv w^2 + slope w + v0
    if curv == 0:
        return None
    slope = v1 - v0 - curv
    w = -slope / (2 * curv)
    return [float(w), float(V(w))]


def _solve(A, b):
    n = len(A)
    M = [row[:] + [bi] for row, bi in zip(A, b)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def inverse_variance(variances):
    n = len(variances)
    A = [[F(0)] * (n + 1) for _ in range(n + 1)]
    for i, v in enumerate(variances):
        A[i][i] = 2 * F(v)
        A[i][n] = A[n][i] = F(1)
    sol = _solve(A, [F(0)] * n + [F(1)])
    w = sol[:n]
    return [[float(x) for x in w], float(sum(x * x * F(v) for x, v in zip(w, variances)))]
