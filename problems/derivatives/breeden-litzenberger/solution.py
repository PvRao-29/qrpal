"""Breeden-Litzenberger: densities and tails from call prices by divided differences.

C(K) = e^{-rT} int (s - K)^+ f(s) ds, so C'(K) = -e^{-rT} Q(S_T > K) and C''(K) = e^{-rT} f(K).
At an interior strike with gaps h1 = K_i - K_{i-1}, h2 = K_{i+1} - K_i, the interpolating quadratic has
    C'' = 2 [ (C_{i+1} - C_i)/h2 - (C_i - C_{i-1})/h1 ] / (h1 + h2)                 (second divided difference)
    C'  = [ h1^2 (C_{i+1} - C_i) + h2^2 (C_i - C_{i-1}) ] / (h1 h2 (h1 + h2))       (one-sided slopes weighted)
which reduce to (C_{i-1} - 2C_i + C_{i+1})/h^2 and (C_{i+1} - C_{i-1})/(2h) on an even grid. The follow-up is the
butterfly strip: e^{-rT} f_i w_i is the price of the butterfly paying about 1 near K_i.

Time O(n), space O(n).
"""
import math


def rn_density(strikes, calls, r, T):
    g = math.exp(r * T)
    out = []
    for i in range(1, len(strikes) - 1):
        h1, h2 = strikes[i] - strikes[i - 1], strikes[i + 1] - strikes[i]
        s1, s2 = (calls[i] - calls[i - 1]) / h1, (calls[i + 1] - calls[i]) / h2
        out.append(g * 2 * (s2 - s1) / (h1 + h2))
    return out


def rn_tail(strikes, calls, r, T):
    g = math.exp(r * T)
    out = []
    for i in range(1, len(strikes) - 1):
        h1, h2 = strikes[i] - strikes[i - 1], strikes[i + 1] - strikes[i]
        d = (h1 * h1 * (calls[i + 1] - calls[i]) + h2 * h2 * (calls[i] - calls[i - 1])) / (h1 * h2 * (h1 + h2))
        out.append(-g * d)
    return out


def price_payoff(strikes, calls, r, T, values):
    f = rn_density(strikes, calls, r, T)
    w = [(strikes[i + 1] - strikes[i - 1]) / 2 for i in range(1, len(strikes) - 1)]
    return math.exp(-r * T) * sum(v * fi * wi for v, fi, wi in zip(values, f, w))
