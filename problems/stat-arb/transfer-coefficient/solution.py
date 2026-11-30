"""The transfer coefficient, ex-ante IR, and the long-only (no-shorting) active portfolio.

Diagonal risk: active weights w, residual vols sigma, alphas a. In risk units, x_i = w_i sigma_i (risk taken) and
y_i = a_i / sigma_i (alpha per unit risk). Then
    IR(w) = w'a / sqrt(w' D w) = x.y / |x|,      the best possible IR* = |y| = sqrt(sum a^2 / sigma^2)
    TC    = x.y / (|x| |y|)  (the cosine between risk taken and risk-adjusted alpha),  so IR = TC * IR*  exactly.
With a_i = IC sigma_i z_i (alpha = IC x vol x score) and sum z^2 = N, IR* = IC sqrt(N): the fundamental law, and
the transfer coefficient is what constraints cost you.

Long-only active portfolio: maximise w'a - (g/2) w'Dw subject to sum w = 0 and w_i >= -b_i (cannot sell more than
the benchmark holds). KKT: w_i = max((a_i - mu) / (g sigma_i^2), -b_i), with mu fixed by sum w = 0. The sum is
continuous, piecewise linear and decreasing in mu, with breakpoints mu_i = a_i + g sigma_i^2 b_i (above mu_i, name
i sits at its bound), so sort the breakpoints, find the piece where the sum crosses zero and solve that linear
equation exactly.

Time O(N log N), space O(N).
"""
import math


def ex_ante_ir(alphas, vols, weights):
    risk = math.sqrt(math.fsum((w * s) ** 2 for w, s in zip(weights, vols)))
    if risk == 0:
        return None
    return math.fsum(w * a for w, a in zip(weights, alphas)) / risk


def transfer_coefficient(alphas, vols, weights):
    risk = math.sqrt(math.fsum((w * s) ** 2 for w, s in zip(weights, vols)))
    best = math.sqrt(math.fsum((a / s) ** 2 for a, s in zip(alphas, vols)))
    if risk == 0 or best == 0:
        return None
    return math.fsum(w * a for w, a in zip(weights, alphas)) / (risk * best)


def long_only_active(alphas, vols, bench, risk_aversion):
    n = len(alphas)
    c = [1 / (risk_aversion * s * s) for s in vols]          # while free, w_i = c_i (a_i - mu)
    m = [a + b / ci for a, b, ci in zip(alphas, bench, c)]   # name i is free exactly when mu < m_i
    order = sorted(range(n), key=lambda i: -m[i])
    if math.fsum(bench) == 0:                                 # nothing can be sold: the only feasible book is 0
        return [0.0] * n
    free_c = free_ca = 0.0
    bound_b = math.fsum(bench)
    mu = None
    for j, i in enumerate(order):                             # free set = the j + 1 largest breakpoints
        free_c += c[i]
        free_ca += c[i] * alphas[i]
        bound_b -= bench[i]
        cand = (free_ca - bound_b) / free_c
        nxt = m[order[j + 1]] if j + 1 < n else -math.inf
        if cand >= nxt:
            mu = cand
            break
    return [max(ci * (a - mu), -b) for ci, a, b in zip(c, alphas, bench)]
