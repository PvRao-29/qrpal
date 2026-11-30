"""Cournot, Bertrand and Stackelberg with linear inverse demand P = a - bQ and constant unit costs.

Cournot. Firm i's first-order condition is a - c_i - bQ - b q_i = 0, i.e. q_i = (P - c_i)/b, for every active firm.
Summing over the k active firms: bQ = kP - sum c, and P = a - bQ give P = (a + sum_active c) / (k + 1). A firm is
active iff c_i < P. Adding firms in increasing order of cost, the k-th cheapest is active iff c_(k) is below the
price with the first k firms; the price falls as cheaper firms join, so the active set is a prefix. Profits
(P - c_i)^2 / b.

Bertrand. Undercutting: any price above the second-lowest cost is undercut; the lowest-cost firm keeps the market
at c_2 (the limit convention), or at its monopoly price (a + c_1)/2 if that is lower. Equal lowest costs: price =
cost, zero profit.

Stackelberg (backward induction). Follower: q_F(q_L) = max(0, (a - c_F - b q_L) / (2b)), zero once q_L >= q_D =
(a - c_F)/b. Leader on [0, q_D): price (a + c_F - b q_L)/2, profit concave with peak (a + c_F - 2 c_L)/(2b). On
[q_D, inf): monopoly profit (a - b q_L - c_L) q_L with peak (a - c_L)/(2b). Clip each peak to its interval and keep
the better (the smaller q_L on a tie).

Time O(n log n) for Cournot (sort), O(n) for Bertrand, O(1) for Stackelberg; space O(n).
"""
from fractions import Fraction as Fr


def _q(x):
    return Fr(repr(x)) if isinstance(x, float) else Fr(x)


def _out(qs, p, cs, b):
    return {"quantities": [float(q) for q in qs], "price": float(p),
            "profits": [float((p - c) * q) for q, c in zip(qs, cs)]}


def cournot(a, b, costs):
    a, b, cs = _q(a), _q(b), [_q(c) for c in costs]
    order = sorted(range(len(cs)), key=lambda i: cs[i])
    k, total, price = 0, Fr(0), a
    for i in order:
        p_try = (a + total + cs[i]) / (k + 2)
        if cs[i] < p_try:
            k, total, price = k + 1, total + cs[i], p_try
        else:
            break
    qs = [max(Fr(0), (price - c) / b) for c in cs]
    return _out(qs, price, cs, b)


def bertrand(a, b, costs):
    a, b, cs = _q(a), _q(b), [_q(c) for c in costs]
    lo = min(cs)
    if lo >= a:
        return _out([Fr(0)] * len(cs), a, cs, b)
    winners = [i for i, c in enumerate(cs) if c == lo]
    if len(winners) > 1:
        p = lo
    else:
        rest = [c for c in cs if c != lo]
        p = (a + lo) / 2 if not rest else min(min(rest), (a + lo) / 2)
    Q = (a - p) / b
    qs = [Q / len(winners) if i in winners else Fr(0) for i in range(len(cs))]
    return _out(qs, p, cs, b)


def stackelberg(a, b, leader_cost, follower_cost):
    a, b, cl, cf = _q(a), _q(b), _q(leader_cost), _q(follower_cost)
    qD = max(Fr(0), (a - cf) / b)
    follower = lambda ql: max(Fr(0), (a - cf - b * ql) / (2 * b))
    price = lambda ql: max(Fr(0), a - b * (ql + follower(ql)))
    profit = lambda ql: (price(ql) - cl) * ql
    cands = []
    if qD > 0:                                       # accommodate: peak clipped to [0, qD]
        cands.append(min(max(Fr(0), (a + cf - 2 * cl) / (2 * b)), qD))
    cands.append(max(qD, (a - cl) / (2 * b), Fr(0)))  # deter / monopoly
    best = min(cands, key=lambda q: (-profit(q), q))
    qs = [best, follower(best)]
    return _out(qs, price(best), [cl, cf], b)
