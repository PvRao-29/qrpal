"""Crank-Nicolson (and the theta scheme) for the Black-Scholes PDE, with the Thomas algorithm.

In time to expiry tau, V_tau = sigma^2 S^2 V_SS / 2 + (r - q) S V_S - r V. On S_j = j dS, central differences give
(L V)_j = a_j V_{j-1} + b_j V_j + c_j V_{j+1} with
    a_j = (sigma^2 j^2 - (r - q) j)/2,  b_j = -sigma^2 j^2 - r,  c_j = (sigma^2 j^2 + (r - q) j)/2.
Theta scheme: (I - theta dt L) V^{n+1} = (I + (1 - theta) dt L) V^n on j = 1..M-1, with Dirichlet values at j = 0 and
j = M taken at the new time level and moved to the right-hand side. theta = 1/2 is Crank-Nicolson (second order in
dt and dS, unconditionally stable, but it does not damp the high-frequency error from the payoff's kink),
theta = 1 is fully implicit, theta = 0 explicit (stable only for small dt). The tridiagonal system is solved by
Thomas elimination (no pivoting needed: the matrix is diagonally dominant when the grid resolves the drift).
The answer is linear interpolation in S between the two nodes around S0.

Time O(M N), space O(M).
"""
import math


def theta_scheme_price(S0, K, T, r, q, sigma, kind, S_max, M, N, theta):
    dS, dt = S_max / M, T / N
    a = [0.5 * (sigma * sigma * j * j - (r - q) * j) for j in range(M + 1)]
    b = [-sigma * sigma * j * j - r for j in range(M + 1)]
    c = [0.5 * (sigma * sigma * j * j + (r - q) * j) for j in range(M + 1)]
    if kind == "call":
        V = [max(j * dS - K, 0.0) for j in range(M + 1)]
        bound = lambda tau: (0.0, S_max * math.exp(-q * tau) - K * math.exp(-r * tau))
    else:
        V = [max(K - j * dS, 0.0) for j in range(M + 1)]
        bound = lambda tau: (K * math.exp(-r * tau), 0.0)
    lo_, di_, up_ = [-theta * dt * a[j] for j in range(M + 1)], [1 - theta * dt * b[j] for j in range(M + 1)], \
        [-theta * dt * c[j] for j in range(M + 1)]
    e = (1 - theta) * dt
    for n in range(N):
        g0, gM = bound((n + 1) * dt)
        rhs = [0.0] * (M + 1)
        for j in range(1, M):
            rhs[j] = V[j] + e * (a[j] * V[j - 1] + b[j] * V[j] + c[j] * V[j + 1])
        rhs[1] -= lo_[1] * g0
        rhs[M - 1] -= up_[M - 1] * gM
        # Thomas on j = 1..M-1
        cp, dp = [0.0] * (M + 1), [0.0] * (M + 1)
        cp[1], dp[1] = up_[1] / di_[1], rhs[1] / di_[1]
        for j in range(2, M):
            den = di_[j] - lo_[j] * cp[j - 1]
            cp[j] = up_[j] / den
            dp[j] = (rhs[j] - lo_[j] * dp[j - 1]) / den
        new = [0.0] * (M + 1)
        new[0], new[M] = g0, gM
        new[M - 1] = dp[M - 1]
        for j in range(M - 2, 0, -1):
            new[j] = dp[j] - cp[j] * new[j + 1]
        V = new
    x = S0 / dS
    j = min(int(x), M - 1)
    w = x - j
    return (1 - w) * V[j] + w * V[j + 1]


def cn_price(S0, K, T, r, q, sigma, kind, S_max, M, N):
    return theta_scheme_price(S0, K, T, r, q, sigma, kind, S_max, M, N, 0.5)
