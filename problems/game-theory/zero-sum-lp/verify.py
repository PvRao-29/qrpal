"""Independent oracle for zero-sum-lp: Shapley-Snow kernels instead of the simplex.

Every extreme optimal strategy pair comes from a square submatrix A[I, J] on which both players equalise: x supported
on I makes every column of J pay the same v, y supported on J makes every row of I pay v. The oracle enumerates all
square submatrices, solves the two (k+1) x (k+1) linear systems in exact fractions, and keeps the solutions with
x >= 0, y >= 0, x guaranteeing at least v against EVERY column and y holding EVERY row to at most v (the definition of
optimality). The value is the common v; for optimal_strategies the extreme optimal strategies found must be unique.

check(): on random games (including ones with many optimal strategies) the reference's x and y must certify its value:
min_j x.A[:, j] = value = max_i A[i, :].y.
"""
from fractions import Fraction
from itertools import combinations
import random


def _solve_sq(M, rhs):
    n = len(M)
    a = [list(r) + [v] for r, v in zip(M, rhs)]
    for i in range(n):
        p = next((r for r in range(i, n) if a[r][i] != 0), None)
        if p is None:
            return None
        a[i], a[p] = a[p], a[i]
        for r in range(n):
            if r != i and a[r][i] != 0:
                f = a[r][i] / a[i][i]
                a[r] = [x - f * y for x, y in zip(a[r], a[i])]
    return [a[i][n] / a[i][i] for i in range(n)]


def _kernels(A):
    Q = [[Fraction(v) for v in row] for row in A]
    m, n = len(Q), len(Q[0])
    xs, ys, vals = set(), set(), set()
    for k in range(1, min(m, n) + 1):
        for I in combinations(range(m), k):
            for J in combinations(range(n), k):
                # x on I: sum_i x_i A[i][j] - v = 0 for j in J, sum x = 1
                Mx = [[Q[i][j] for i in I] + [Fraction(-1)] for j in J] + [[Fraction(1)] * k + [Fraction(0)]]
                sx = _solve_sq(Mx, [Fraction(0)] * k + [Fraction(1)])
                if sx is None or any(t < 0 for t in sx[:k]):
                    continue
                My = [[Q[i][j] for j in J] + [Fraction(-1)] for i in I] + [[Fraction(1)] * k + [Fraction(0)]]
                sy = _solve_sq(My, [Fraction(0)] * k + [Fraction(1)])
                if sy is None or any(t < 0 for t in sy[:k]) or sy[k] != sx[k]:
                    continue
                v = sx[k]
                x = [Fraction(0)] * m
                y = [Fraction(0)] * n
                for t, i in enumerate(I):
                    x[i] = sx[t]
                for t, j in enumerate(J):
                    y[j] = sy[t]
                if all(sum(x[i] * Q[i][j] for i in range(m)) >= v for j in range(n)) and \
                   all(sum(Q[i][j] * y[j] for j in range(n)) <= v for i in range(m)):
                    xs.add(tuple(x))
                    ys.add(tuple(y))
                    vals.add(v)
    assert len(vals) == 1, vals
    return vals.pop(), xs, ys


def game_value(A):
    return float(_kernels(A)[0])


def optimal_strategies(A):
    _, xs, ys = _kernels(A)
    if len(xs) != 1 or len(ys) != 1:
        raise ValueError(f"optimal strategies are not unique: {len(xs)} x, {len(ys)} y")
    return [[float(v) for v in xs.pop()], [float(v) for v in ys.pop()]]


def check(ref):
    rng = random.Random(11)
    fails = []
    for _ in range(60):
        m, n = rng.randint(1, 5), rng.randint(1, 5)
        A = [[rng.randint(-3, 3) for _ in range(n)] for _ in range(m)]
        v = ref["game_value"](A)
        x, y = ref["optimal_strategies"](A)
        lo = min(sum(x[i] * A[i][j] for i in range(m)) for j in range(n))
        hi = max(sum(A[i][j] * y[j] for j in range(n)) for i in range(m))
        if abs(lo - v) > 1e-9 or abs(hi - v) > 1e-9 or abs(sum(x) - 1) > 1e-9 or abs(sum(y) - 1) > 1e-9 \
                or min(x) < -1e-12 or min(y) < -1e-12:
            fails.append(f"strategies do not certify the value on {A}: {lo} <= {v} <= {hi}")
    return fails
