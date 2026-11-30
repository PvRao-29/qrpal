"""Capacity of a strategy under square-root market impact, and splitting capital across strategies.

Impact. Trading Q dollars of a name with daily dollar volume V and daily volatility sigma costs Q * Y sigma sqrt(Q/V)
(the square-root law). If each rebalance trades theta_i A dollars in name i, and there are m rebalances a year,
the annual impact cost is m Y sum_i sigma_i (theta_i A)^1.5 / sqrt(V_i) = K A^1.5.

Capacity. Annual P&L at AUM A: net(A) = (alpha - c) A - K A^1.5, with alpha the gross alpha and c the linear cost
(spread) per dollar of AUM per year. net is concave; net'(A) = 0 gives sqrt(A*) = 2 (alpha - c) / (3 K), so
    A* = (2 (alpha - c) / (3K))^2,  net(A*) = (alpha - c) A* / 3,  and net = 0 again at A0 = ((alpha - c)/K)^2 = 2.25 A*.
Beyond A*, each extra dollar lowers the dollar P&L; the return on capital falls all the way from 0.

Allocation. Maximise sum_i (a_i x_i - k_i x_i^1.5) with sum x = A, x >= 0. KKT: a_i - 1.5 k_i sqrt(x_i) = mu for
x_i > 0 and a_i <= mu for x_i = 0, so x_i = ((a_i - mu)+ / (1.5 k_i))^2 with mu set by the budget (mu < 0 once A is
beyond every strategy's own optimum). The active set is the strategies with the largest a_i; for each candidate set,
sum c_i (a_i - mu)^2 = A (c_i = 1 / (2.25 k_i^2)) is a quadratic in mu whose root below min a_i is taken, and the set
is right when that root lies above the next a. It is solved for t = a_max - mu, so the leader's x has no cancellation.

Time O(N) and O(N log N). Space O(N).
"""
import math


def impact_coefficient(trade_fracs, vols, volumes, y_coef, rebalances):
    return rebalances * y_coef * math.fsum(s * th ** 1.5 / math.sqrt(v) for th, s, v in zip(trade_fracs, vols, volumes))


def capacity(alpha, linear_cost, k):
    edge = alpha - linear_cost
    if edge <= 0:
        return None
    a_star = (2 * edge / (3 * k)) ** 2
    return [a_star, edge * a_star / 3, (edge / k) ** 2]


def allocate(aum, alphas, ks):
    n = len(alphas)
    if aum == 0:
        return [0.0] * n
    order = sorted(range(n), key=lambda i: -alphas[i])
    top = alphas[order[0]]
    # Work with t = top - mu >= 0 and e_i = top - a_i >= 0, so x_i = c_i (t - e_i)^2: no cancellation for the leader.
    sa = sb = sd = 0.0
    t = None
    for j, i in enumerate(order):
        c = 1 / (2.25 * ks[i] ** 2)
        e = top - alphas[i]
        sa += c
        sb += c * e
        sd += c * e * e
        # sa t^2 - 2 sb t + (sd - aum) = 0: take the larger root
        t_cand = (sb + math.sqrt(max(sb * sb - sa * (sd - aum), 0.0))) / sa
        if j + 1 == n or t_cand <= top - alphas[order[j + 1]]:
            t = t_cand
            break
    return [max(t - (top - a), 0.0) ** 2 / (2.25 * k * k) for a, k in zip(alphas, ks)]
