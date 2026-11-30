"""Independent oracle for the absorbing chain: first-step equations, solved exactly.

For transient s:  t_s = 1 + sum_t P[s][t] t_t  (t = 0 on absorbing states), and for each absorbing a,
h_s(a) = sum_t P[s][t] h_t(a)  (h = 1 at a, 0 at the other absorbing states). One elimination in exact fractions
with all right-hand sides at once. (The reference solves the transposed "expected visits" system in floats.)
"""
from fractions import Fraction as F


def _solve_all(P):
    m = len(P)
    absorbing = [a for a in range(m) if P[a][a] == 1]
    trans = [s for s in range(m) if P[s][s] != 1]
    idx = {s: k for k, s in enumerate(trans)}
    n, r = len(trans), 1 + len(absorbing)
    A = []
    for s in trans:
        row = [F(0)] * n
        row[idx[s]] += 1
        for t in trans:
            row[idx[t]] -= F(P[s][t])
        rhs = [F(1)] + [F(P[s][a]) for a in absorbing]
        A.append(row + rhs)
    for c in range(n):
        piv = next(k for k in range(c, n) if A[k][c] != 0)
        A[c], A[piv] = A[piv], A[c]
        inv = 1 / A[c][c]
        A[c] = [x * inv for x in A[c]]
        for k in range(n):
            if k != c and A[k][c] != 0:
                f = A[k][c]
                A[k] = [x - f * y for x, y in zip(A[k], A[c])]
    sol = {s: A[idx[s]][n:] for s in trans}
    return absorbing, sol


def expected_steps(P, start):
    if P[start][start] == 1:
        return 0.0
    _, sol = _solve_all(P)
    return float(sol[start][0])


def absorption_probs(P, start):
    m = len(P)
    out = [0.0] * m
    if P[start][start] == 1:
        out[start] = 1.0
        return out
    absorbing, sol = _solve_all(P)
    for k, a in enumerate(absorbing):
        out[a] = float(sol[start][1 + k])
    return out
