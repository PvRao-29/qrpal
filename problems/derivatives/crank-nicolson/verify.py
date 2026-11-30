"""Independent oracle for the Crank-Nicolson / theta scheme: dense matrices, no Thomas algorithm.

The scheme is assembled as full (M+1) x (M+1) matrices over ALL nodes, boundaries included: A (implicit side) and
B (explicit side) have the theta-weighted tridiagonal rows of the discretised operator in the interior, and the
boundary rows of A are identity rows whose right-hand side is the Dirichlet value at the new time, so the boundary
conditions are imposed as equations rather than eliminated by hand. A is inverted once by Gauss-Jordan elimination
with partial pivoting (dense, O(M^3)); each time step is then V <- A^{-1} (B V + g). Grids with M > 250 are skipped
(covers); those tests are pinned to the Black-Scholes closed form at the grid's accuracy instead. check() tests
second-order convergence of the reference: halving dS and dt divides the error against the closed form by about 4."""
import math
from operator import mul


def covers(test):
    return test["args"][8] <= 250


def _inverse(A):
    n = len(A)
    M = [row[:] + [1.0 if i == j else 0.0 for j in range(n)] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(M[i][c]))
        M[c], M[p] = M[p], M[c]
        piv = M[c][c]
        M[c] = [x / piv for x in M[c]]
        for i in range(n):
            if i != c:
                f = M[i][c]
                if f != 0.0:
                    rc = M[c]
                    M[i] = [x - f * y for x, y in zip(M[i], rc)]
    return [row[n:] for row in M]


def theta_scheme_price(S0, K, T, r, q, sigma, kind, S_max, M, N, theta):
    dS, dt = S_max / M, T / N
    n = M + 1
    A = [[0.0] * n for _ in range(n)]
    B = [[0.0] * n for _ in range(n)]
    A[0][0] = A[M][M] = 1.0
    for j in range(1, M):
        S = j * dS
        # operator in S-space: sigma^2 S^2/2 V_SS + (r - q) S V_S - r V, central differences
        lo = 0.5 * sigma * sigma * S * S / dS ** 2 - 0.5 * (r - q) * S / dS
        hi = 0.5 * sigma * sigma * S * S / dS ** 2 + 0.5 * (r - q) * S / dS
        mid = -sigma * sigma * S * S / dS ** 2 - r
        A[j][j - 1], A[j][j], A[j][j + 1] = -theta * dt * lo, 1 - theta * dt * mid, -theta * dt * hi
        B[j][j - 1], B[j][j], B[j][j + 1] = (1 - theta) * dt * lo, 1 + (1 - theta) * dt * mid, (1 - theta) * dt * hi
    Ainv = _inverse(A)
    if kind == "call":
        V = [max(j * dS - K, 0.0) for j in range(n)]
        g = lambda tau: (0.0, S_max * math.exp(-q * tau) - K * math.exp(-r * tau))
    else:
        V = [max(K - j * dS, 0.0) for j in range(n)]
        g = lambda tau: (K * math.exp(-r * tau), 0.0)
    for k in range(N):
        rhs = [sum(map(mul, row, V)) for row in B]
        rhs[0], rhs[M] = g((k + 1) * dt)
        V = [sum(map(mul, row, rhs)) for row in Ainv]
    x = S0 / dS
    j = min(int(x), M - 1)
    w = x - j
    return (1 - w) * V[j] + w * V[j + 1]


def cn_price(S0, K, T, r, q, sigma, kind, S_max, M, N):
    return theta_scheme_price(S0, K, T, r, q, sigma, kind, S_max, M, N, 0.5)


def check(ref):
    N_ = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    S, K, T, r, q, v = 100, 100, 1, 0.05, 0.0, 0.2
    d1 = (math.log(S / K) + (r - q + v * v / 2) * T) / (v * math.sqrt(T))
    bs = S * N_(d1) - K * math.exp(-r * T) * N_(d1 - v)
    e1 = ref["cn_price"](S, K, T, r, q, v, "call", 400, 200, 200) - bs
    e2 = ref["cn_price"](S, K, T, r, q, v, "call", 400, 400, 400) - bs
    if not 3 < e1 / e2 < 5:
        fails = [f"error ratio {e1 / e2} on halving the grid, expected about 4"]
    else:
        fails = []
    return fails
