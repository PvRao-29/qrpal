"""Correlated equilibria as a linear program.

Variables p_ij >= 0. Incentive rows (written as <= 0):
    row i -> i':     sum_j p_ij (A_i'j - A_ij) <= 0
    column j -> j':  sum_i p_ij (B_ij' - B_ij) <= 0
and sum p = 1. Objective c_ij = w1 A_ij + w2 B_ij.

Getting a feasible start for free: the incentive constraints are homogeneous (a cone). Shift the objective by K so
that every c_ij + K >= 1 and relax sum p = 1 to sum p <= 1. Then p = 0 is feasible (all right-hand sides are >= 0),
and at the optimum sum p = 1, because any feasible p != 0 can be scaled up to sum 1 inside the cone with a larger
positive objective, and the cone contains a distribution (a Nash equilibrium exists). So the optimum of the original
problem is z - K.

Simplex: tableau, exact fractions, Bland's rule. The many zero right-hand sides make the LP highly degenerate, and
Bland's rule is what prevents cycling.

Size: mn variables, m(m-1) + n(n-1) + 1 constraints. Each pivot O(rows * cols); pivots are few in practice.
"""
from fractions import Fraction

TOL = 1e-9


def _q(x):
    return Fraction(repr(x)) if isinstance(x, float) else Fraction(x)


def _incentive_rows(A, B):
    m, n = len(A), len(A[0])
    rows = []
    for i in range(m):
        for i2 in range(m):
            if i2 != i:
                r = [Fraction(0)] * (m * n)
                for j in range(n):
                    r[i * n + j] = _q(A[i2][j]) - _q(A[i][j])
                rows.append(r)
    for j in range(n):
        for j2 in range(n):
            if j2 != j:
                r = [Fraction(0)] * (m * n)
                for i in range(m):
                    r[i * n + j] = _q(B[i][j2]) - _q(B[i][j])
                rows.append(r)
    return rows


def is_correlated_equilibrium(A, B, P):
    m, n = len(A), len(A[0])
    flat = [P[i][j] for i in range(m) for j in range(n)]
    if min(flat) < -TOL or abs(sum(flat) - 1) > TOL:
        return False
    return all(sum(-float(g) * p for g, p in zip(r, flat)) >= -TOL for r in _incentive_rows(A, B))


def _simplex_max(M, b, c):
    rows, cols = len(M), len(c)
    T = [list(M[r]) + [Fraction(int(r == k)) for k in range(rows)] + [b[r]] for r in range(rows)]
    obj = [-v for v in c] + [Fraction(0)] * (rows + 1)
    basis = [cols + r for r in range(rows)]
    while True:
        e = next((j for j in range(cols + rows) if obj[j] < 0), None)
        if e is None:
            break
        best = None
        for r in range(rows):
            if T[r][e] > 0:
                ratio = T[r][-1] / T[r][e]
                if best is None or ratio < best[0] or (ratio == best[0] and basis[r] < basis[best[1]]):
                    best = (ratio, r)
        r = best[1]                         # never unbounded: sum p <= 1 bounds every variable
        T[r] = [v / T[r][e] for v in T[r]]
        for k in range(rows):
            if k != r and T[k][e] != 0:
                f = T[k][e]
                T[k] = [x - f * y for x, y in zip(T[k], T[r])]
        f = obj[e]
        obj = [x - f * y for x, y in zip(obj, T[r])]
        basis[r] = e
    x = [Fraction(0)] * cols
    for r, j in enumerate(basis):
        if j < cols:
            x[j] = T[r][-1]
    return obj[-1], x


def _ce_lp(A, B, w1, w2):
    """(optimal value, an optimal distribution as a flat list of fractions)."""
    m, n = len(A), len(A[0])
    c = [_q(w1) * _q(A[i][j]) + _q(w2) * _q(B[i][j]) for i in range(m) for j in range(n)]
    K = 1 - min(c)
    M = _incentive_rows(A, B) + [[Fraction(1)] * (m * n)]
    b = [Fraction(0)] * (len(M) - 1) + [Fraction(1)]
    z, p = _simplex_max(M, b, [v + K for v in c])
    assert sum(p) == 1
    return z - K, p


def ce_optimum(A, B, w1, w2):
    return float(_ce_lp(A, B, w1, w2)[0])
