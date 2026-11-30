"""Variance swap fair strike from an option strip, and variance-swap P&L.

Ito: d ln S = dS/S - sigma^2 dt / 2, so realised variance = 2 [int dS/S - ln(S_T/S_0)]. The first term is a
dynamic stock position with zero cost under Q (after financing); the second is a log contract. Carr-Madan with
expansion point K_*:
    -ln(S_T/K_*) = -(S_T - K_*)/K_* + int_0^{K_*} (K - S_T)^+ / K^2 dK + int_{K_*}^inf (S_T - K)^+ / K^2 dK,
so E[variance] T = (2 e^{rT}) [puts below K_*, calls above, each weighted dK/K^2] - 2 (F/K_* - 1 - ln(F/K_*)),
and the last term is about (F/K_* - 1)^2. The discrete rule replaces the integrals by a sum with dK_i = half the
distance between neighbours (one-sided at the ends) and averages the put and call at K_*.
P&L: variance notional N_vega / (2 sqrt(K_var)) times (realised variance - K_var), realised = A/m sum (ln r_j)^2.

Time O(n) and O(m), space O(1).
"""
import math


def var_swap_strike(strikes, puts, calls, F, r, T):
    n = len(strikes)
    star = max(i for i in range(n) if strikes[i] <= F)
    g = math.exp(r * T)
    tot = 0.0
    for i, k in enumerate(strikes):
        if i == 0:
            dk = strikes[1] - strikes[0]
        elif i == n - 1:
            dk = strikes[-1] - strikes[-2]
        else:
            dk = (strikes[i + 1] - strikes[i - 1]) / 2
        q = puts[i] if i < star else calls[i] if i > star else (puts[i] + calls[i]) / 2
        tot += dk / (k * k) * q
    return 2 * g / T * tot - (F / strikes[star] - 1) ** 2 / T


def var_swap_pnl(path, k_var, vega_notional, periods_per_year):
    m = len(path) - 1
    rv = periods_per_year / m * sum(math.log(path[j] / path[j - 1]) ** 2 for j in range(1, m + 1))
    return vega_notional / (2 * math.sqrt(k_var)) * (rv - k_var)
