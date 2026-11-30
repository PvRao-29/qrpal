"""Independent oracle for streak: build the absorbing Markov chain and solve (I - Q) E = 1 exactly.

- k successes in a row: transient states = current streak 0 .. k-1; a success moves s -> s + 1 (k absorbs), a
  failure moves to 0;
- any face k times in a row on an n-sided die: transient states = "no roll yet" and current run length 1 .. k-1;
  the same face again extends the run (prob 1/n), another face restarts it at 1.
Gaussian elimination in exact fractions, no recursion on e.
"""
from fractions import Fraction as F


def _solve_chain(Q):
    """Expected steps to absorption from state 0: solve (I - Q) E = 1."""
    m = len(Q)
    A = [[(F(1) if i == j else F(0)) - Q[i][j] for j in range(m)] + [F(1)] for i in range(m)]
    for c in range(m):
        piv = next(r for r in range(c, m) if A[r][c] != 0)
        A[c], A[piv] = A[piv], A[c]
        for r in range(m):
            if r != c and A[r][c] != 0:
                f = A[r][c] / A[c][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    return A[0][m] / A[0][0]


def expected_trials(p, k):
    p = F(p)
    Q = [[F(0)] * k for _ in range(k)]
    for s in range(k):
        Q[s][0] += 1 - p
        if s + 1 < k:
            Q[s][s + 1] += p
    return float(_solve_chain(Q))


def expected_rolls_any_face(n, k):
    if k == 1:
        return 1.0
    same = F(1, n)
    # state 0 = no roll yet; state r (1 .. k-1) = current run of length r
    Q = [[F(0)] * k for _ in range(k)]
    Q[0][1] = F(1)
    for r in range(1, k):
        Q[r][1] += 1 - same
        if r + 1 < k:
            Q[r][r + 1] += same
    return float(_solve_chain(Q))
