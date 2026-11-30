"""Zero-sum games by linear programming (a tableau simplex in exact fractions).

Shift: add c so that every entry of A' = A + c is positive; this adds c to the value and changes no strategy, and it
makes the value positive. Then, with w = y / v' (v' the value of A'), the column player's problem becomes
    maximise sum_j w_j   subject to   A' w <= 1,  w >= 0,
an LP whose origin is feasible (so no phase 1 is needed). At the optimum sum_j w_j = 1/v'. Its dual,
    minimise sum_i u_i   subject to   A'^T u >= 1,  u >= 0,
is the row player's problem with u = x / v'; the optimal u are read from the final tableau as the reduced costs of
the slack variables. So: v = 1 / z - c, y = w / z, x = u / z with z the optimal objective.

The simplex uses Bland's rule (smallest index enters, ties in the ratio test broken by smallest basic index), which
cannot cycle on degenerate games, and exact fractions, so ties and degeneracy are decided exactly.

Time: each pivot is O(m n); the number of pivots is small in practice (exponential in the worst case). Space O(m n).
"""
from fractions import Fraction


def _simplex_max(M, b, c):
    """max c.w s.t. M w <= b, w >= 0 with b >= 0. Returns (z, w, u) with u the dual solution."""
    m, n = len(M), len(M[0])
    T = [list(M[i]) + [Fraction(int(i == k)) for k in range(m)] + [b[i]] for i in range(m)]
    obj = [-cj for cj in c] + [Fraction(0)] * m + [Fraction(0)]       # reduced costs row
    basis = [n + i for i in range(m)]
    while True:
        enter = next((j for j in range(n + m) if obj[j] < 0), None)
        if enter is None:
            break
        best = None
        for i in range(m):
            if T[i][enter] > 0:
                ratio = T[i][-1] / T[i][enter]
                if best is None or ratio < best[0] or (ratio == best[0] and basis[i] < basis[best[1]]):
                    best = (ratio, i)
        if best is None:
            raise ValueError("unbounded")
        r = best[1]
        piv = T[r][enter]
        T[r] = [v / piv for v in T[r]]
        for i in range(m):
            if i != r and T[i][enter] != 0:
                f = T[i][enter]
                T[i] = [a - f * bb for a, bb in zip(T[i], T[r])]
        f = obj[enter]
        obj = [a - f * bb for a, bb in zip(obj, T[r])]
        basis[r] = enter
    w = [Fraction(0)] * n
    for i, j in enumerate(basis):
        if j < n:
            w[j] = T[i][-1]
    return obj[-1], w, obj[n:n + m]


def _solve(A):
    Q = [[Fraction(a) for a in row] for row in A]
    c = 1 - min(min(row) for row in Q)                     # A + c has every entry >= 1
    M = [[a + c for a in row] for row in Q]
    m, n = len(M), len(M[0])
    z, w, u = _simplex_max(M, [Fraction(1)] * m, [Fraction(1)] * n)
    return 1 / z - c, [ui / z for ui in u], [wj / z for wj in w]


def game_value(A):
    return float(_solve(A)[0])


def optimal_strategies(A):
    _, x, y = _solve(A)
    return [[float(v) for v in x], [float(v) for v in y]]
