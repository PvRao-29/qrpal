"""Absorbing Markov chains: expected time to absorption and where the chain ends up.

Order the states as transient then absorbing, so P = [[Q, R], [0, I]]. The fundamental matrix
N = (I - Q)^-1 = I + Q + Q^2 + ... counts expected visits: N[s][t] is the expected number of steps spent in
transient state t when starting from s. Therefore

    expected steps from s         = sum_t N[s][t]
    P(end in absorbing a | s)     = sum_t N[s][t] * R[t][a]

Both need only row s of N, i.e. the vector v with v (I - Q) = e_s. That is one linear system,
(I - Q)^T v = e_s, solved here by Gaussian elimination with partial pivoting. (Equivalently: first-step
analysis, t = 1 + Q t and B = R + Q B.)

Time O(m^3) for m transient states, space O(m^2).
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


def _visits(P, start):
    """(transient states, expected visits to each of them starting from `start`)."""
    trans = [s for s in range(len(P)) if P[s][s] != 1]
    A = [[(1.0 if a == b else 0.0) - P[b][a] for b in trans] for a in trans]      # (I - Q) transposed
    rhs = [1.0 if s == start else 0.0 for s in trans]
    return trans, _solve(A, rhs)


def expected_steps(P: list, start: int) -> float:
    if P[start][start] == 1:
        return 0.0
    _, v = _visits(P, start)
    return sum(v)


def absorption_probs(P: list, start: int) -> list:
    n = len(P)
    out = [0.0] * n
    if P[start][start] == 1:
        out[start] = 1.0
        return out
    trans, v = _visits(P, start)
    for a in range(n):
        if P[a][a] == 1:
            out[a] = sum(vt * P[t][a] for t, vt in zip(trans, v))
    return out
