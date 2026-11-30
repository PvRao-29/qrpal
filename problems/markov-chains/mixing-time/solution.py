"""Mixing time.

Stationary distribution by the GTH algorithm (Grassmann, Taksar and Heyman): Gaussian elimination on the balance
equations written so that it only adds and divides positive numbers. Censor the chain to states 0..k-1 one state
at a time: the weight of the removed state k is redistributed along its paths, k -> j becoming
i -> k -> j. It stays accurate when some transition probabilities are 1e-9 and the chain is close to splitting.

Distance. d(n) = 1/2 sum_j |mu_n(j) - pi_j| with mu_n = e_start P^n. Since pi P = pi,
mu_{n+1} - pi = (mu_n - pi) P, and multiplying a signed vector by a stochastic matrix never increases its
absolute sum, so d(n) is non-increasing.

Huge n. Square P repeatedly: P, P^2, P^4, ... (m^3 per squaring). e_start P^n multiplies the vector by the
squares of the set bits of n (m^2 each).

Mixing time = smallest n with d(n) <= eps. Square until d(2^K) <= eps; the answer lies in (2^(K-1), 2^K]. Then
binary lifting from the top bit down: keep the vector at the largest n found so far with d(n) > eps, and try
adding 2^k for k = K-1, ..., 0. The answer is that n + 1. Monotonicity makes this exact.

Spectral gap (2 or 3 states). The eigenvalue 1 comes with the stationary vector, so the other eigenvalues add up
to tr P - 1 and multiply to det P (3 states), or the other one is tr P - 1 (2 states). For a reversible chain they
are real: the roots of x^2 - (tr P - 1) x + det P. gamma* = 1 - max |lambda| over those.

Time O(m^3 log t) for both functions (t = n or the mixing time), space O(m^2 log t).
"""
import math


def stationary(P):
    m = len(P)
    A = [list(map(float, row)) for row in P]
    for k in range(m - 1, 0, -1):
        s = sum(A[k][j] for j in range(k))               # probability of leaving k towards the states still kept
        for i in range(k):
            A[i][k] /= s
        for i in range(k):
            aik = A[i][k]
            if aik:
                rowi, rowk = A[i], A[k]
                for j in range(k):
                    rowi[j] += aik * rowk[j]
    pi = [1.0] + [0.0] * (m - 1)
    for k in range(1, m):
        pi[k] = sum(pi[i] * A[i][k] for i in range(k))
    total = sum(pi)
    return [x / total for x in pi]


def _matmul(A, B):
    m = len(A)
    out = []
    for i in range(m):
        row = [0.0] * m
        for k, a in enumerate(A[i]):
            if a:
                bk = B[k]
                for j in range(m):
                    row[j] += a * bk[j]
        out.append(row)
    return out


def _vecmat(v, M):
    m = len(M)
    out = [0.0] * m
    for k, a in enumerate(v):
        if a:
            mk = M[k]
            for j in range(m):
                out[j] += a * mk[j]
    return out


def _tv(v, pi):
    return 0.5 * sum(abs(a - b) for a, b in zip(v, pi))


def tv_distance(P, start, n):
    m = len(P)
    pi = stationary(P)
    v = [0.0] * m
    v[start] = 1.0
    M = [list(map(float, row)) for row in P]
    while n:
        if n & 1:
            v = _vecmat(v, M)
        n >>= 1
        if n:
            M = _matmul(M, M)
    return _tv(v, pi)


def mixing_time(P, start, eps):
    m = len(P)
    pi = stationary(P)
    e = [0.0] * m
    e[start] = 1.0
    if _tv(e, pi) <= eps:
        return 0
    squares = [[list(map(float, row)) for row in P]]       # squares[k] = P^(2^k)
    while _tv(_vecmat(e, squares[-1]), pi) > eps:
        squares.append(_matmul(squares[-1], squares[-1]))
    n, v = 0, e                                            # invariant: d(n) > eps and v = e P^n
    for k in range(len(squares) - 2, -1, -1):
        w = _vecmat(v, squares[k])
        if _tv(w, pi) > eps:
            n, v = n + (1 << k), w
    return n + 1


def spectral_gap(P):
    m = len(P)
    if m == 2:
        lams = [P[0][0] + P[1][1] - 1.0]
    else:
        tr = P[0][0] + P[1][1] + P[2][2]
        det = (P[0][0] * (P[1][1] * P[2][2] - P[1][2] * P[2][1])
               - P[0][1] * (P[1][0] * P[2][2] - P[1][2] * P[2][0])
               + P[0][2] * (P[1][0] * P[2][1] - P[1][1] * P[2][0]))
        s = tr - 1.0                                       # lambda_2 + lambda_3
        disc = max(s * s - 4.0 * det, 0.0)                 # real for a reversible chain; clip rounding
        r = math.sqrt(disc)
        lams = [(s + r) / 2.0, (s - r) / 2.0]
    return 1.0 - max(abs(x) for x in lams)
