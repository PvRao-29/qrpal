"""Independent oracle for the stationary distribution, in exact fractions.

- stationary: the Grassmann-Taksar-Heyman (GTH) state-reduction algorithm. Censor the chain one state at a time
  (state n-1 first): removing state k redistributes its outgoing probability over the states that remain, scaled by
  1 / (probability of leaving k to them); then build pi back up, pi_k = sum_{j<k} pi_j P_k[j][k] / s_k. No balance
  equations are solved, and GTH never subtracts, which is why it is the method of choice in floating point too.
- mean_first_passage: solve h_k = 1 + sum_{l != j} P[k][l] h_l exactly;
- mean_return_time: from first passages, 1 + sum_{k != i} P[i][k] h_k(to i), not 1 / pi_i.
"""
from fractions import Fraction as F


def stationary(P):
    n = len(P)
    A = [[F(x) for x in row] for row in P]
    s = [F(0)] * n
    for k in range(n - 1, 0, -1):
        s[k] = sum(A[k][j] for j in range(k))            # probability of leaving k to a lower state
        for i in range(k):
            if A[i][k] != 0:
                for j in range(k):
                    A[i][j] += A[i][k] * A[k][j] / s[k]
    pi = [F(1)] + [F(0)] * (n - 1)
    for k in range(1, n):
        pi[k] = sum(pi[j] * A[j][k] for j in range(k)) / s[k]
    total = sum(pi)
    return [float(x / total) for x in pi]


def _passage(P, j):
    n = len(P)
    others = [k for k in range(n) if k != j]
    idx = {k: r for r, k in enumerate(others)}
    m = len(others)
    M = [[(F(1) if a == b else F(0)) - F(P[a][b]) for b in others] + [F(1)] for a in others]
    for c in range(m):
        piv = next(r for r in range(c, m) if M[r][c] != 0)
        M[c], M[piv] = M[piv], M[c]
        inv = 1 / M[c][c]
        M[c] = [x * inv for x in M[c]]
        for r in range(m):
            if r != c and M[r][c] != 0:
                f = M[r][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return {k: M[idx[k]][m] for k in others}


def mean_first_passage(P, i, j):
    return float(_passage(P, j)[i])


def mean_return_time(P, i):
    if len(P) == 1:
        return 1.0
    h = _passage(P, i)
    return float(1 + sum(F(P[i][k]) * h[k] for k in h))
