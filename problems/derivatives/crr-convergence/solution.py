"""CRR binomial tree for European options, and its error against Black-Scholes.

dt = T/n, u = e^{sigma sqrt dt}, d = 1/u, p = (e^{(r-q) dt} - d)/(u - d), which must lie in (0, 1) (no arbitrage
on the tree). Backward induction V_i,j = e^{-r dt} (p V_{i+1,j+1} + (1 - p) V_{i+1,j}) from the payoff at the n + 1
terminal nodes S u^j d^{n-j}. (For a European option this equals the binomial sum
e^{-rT} sum_j C(n,j) p^j (1-p)^{n-j} payoff_j, which is O(n).)
Convergence: the error is O(1/n), and its leading term depends on where ln K falls between the terminal log-nodes
(spacing 2 sigma sqrt dt). At the money the strike sits on a node for even n and midway between two for odd n, so
the error alternates in sign; averaging n and n + 1 cancels most of it.

Time O(n^2), space O(n).
"""
import math


def crr_price(S, K, T, r, q, sigma, n, kind):
    dt = T / n
    u = math.exp(sigma * math.sqrt(dt))
    d = 1 / u
    p = (math.exp((r - q) * dt) - d) / (u - d)
    if not 0 < p < 1:
        return None
    disc = math.exp(-r * dt)
    a, b = disc * p, disc * (1 - p)
    if kind == "call":
        v = [max(S * u ** (2 * j - n) - K, 0.0) for j in range(n + 1)]
    else:
        v = [max(K - S * u ** (2 * j - n), 0.0) for j in range(n + 1)]
    for m in range(n, 0, -1):
        v = [a * v[j + 1] + b * v[j] for j in range(m)]
    return v[0]


def _bs(S, K, T, r, q, sigma, kind):
    N = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    sd = sigma * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / sd
    d2 = d1 - sd
    if kind == "call":
        return S * math.exp(-q * T) * N(d1) - K * math.exp(-r * T) * N(d2)
    return K * math.exp(-r * T) * N(-d2) - S * math.exp(-q * T) * N(-d1)


def crr_error(S, K, T, r, q, sigma, n, kind):
    c = crr_price(S, K, T, r, q, sigma, n, kind)
    return None if c is None else c - _bs(S, K, T, r, q, sigma, kind)


def crr_smoothed(S, K, T, r, q, sigma, n, kind):
    a, b = crr_price(S, K, T, r, q, sigma, n, kind), crr_price(S, K, T, r, q, sigma, n + 1, kind)
    return None if a is None or b is None else (a + b) / 2
