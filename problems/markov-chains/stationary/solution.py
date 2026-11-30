"""Stationary distribution, mean return time and mean first-passage time of a finite irreducible chain.

Stationary distribution. pi P = pi is n equations of rank n - 1 (the columns of P - I sum to zero), so drop
one of them and put sum(pi) = 1 in its place. For an irreducible chain the resulting system has exactly one
solution, and it is strictly positive. Solving beats iterating pi <- pi P: iteration converges slowly when
the chain mixes slowly and not at all when the chain is periodic.

Mean return time. Over a long run the chain spends a fraction pi_i of its time in i, and the visits to i are
separated by i.i.d. return times, so the mean return time is 1 / pi_i (Kac's formula).

Mean first passage. Make j absorbing. With h_k = E[steps to reach j from k], h_j = 0 and
h_k = 1 + sum_{l != j} P[k][l] h_l for k != j: the system (I - Q) h = 1 with Q = P without row and column j.

Time O(n^3) each, space O(n^2).
"""


def _solve(A, b):
    """Solve A x = b (A square, non-singular) by Gaussian elimination with partial pivoting."""
    n = len(A)
    M = [list(map(float, A[i])) + [float(b[i])] for i in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            if f:
                for k in range(c, n + 1):
                    M[r][k] -= f * M[c][k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (M[r][n] - sum(M[r][k] * x[k] for k in range(r + 1, n))) / M[r][r]
    return x


def stationary(P: list) -> list:
    n = len(P)
    # row c of A is the balance equation for state c: sum_k pi_k P[k][c] - pi_c = 0
    A = [[P[k][c] - (1.0 if k == c else 0.0) for k in range(n)] for c in range(n)]
    A[n - 1] = [1.0] * n                                   # replace the redundant equation by sum(pi) = 1
    b = [0.0] * (n - 1) + [1.0]
    return _solve(A, b)


def mean_return_time(P: list, i: int) -> float:
    return 1.0 / stationary(P)[i]


def mean_first_passage(P: list, i: int, j: int) -> float:
    others = [k for k in range(len(P)) if k != j]
    A = [[(1.0 if k == l else 0.0) - P[k][l] for l in others] for k in others]
    h = _solve(A, [1.0] * len(others))
    return h[others.index(i)]
