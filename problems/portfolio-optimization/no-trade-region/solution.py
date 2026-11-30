"""No-trade band for one asset under proportional (and quadratic) trading costs.

Utility of moving from x to y: U(y) = mu y - (g/2) s^2 y^2 - cb (y - x)+ - cs (x - y)+ - (k/2)(y - x)^2.
U is strictly concave; its one-sided derivatives at y = x are mu - g s^2 x - cb (buying) and mu - g s^2 x + cs
(selling). Not trading is optimal iff the first is <= 0 <= the second, i.e.

    lo = (mu - cb) / (g s^2)  <=  x  <=  hi = (mu + cs) / (g s^2).

The band contains the frictionless target mu / (g s^2) and has width (cb + cs) / (g s^2). It does not depend on
the quadratic cost k, which only matters once you trade. Below the band, set the derivative of the buying branch
to zero: mu - g s^2 y - cb - k (y - x) = 0, y = (mu - cb + k x) / (g s^2 + k), a step towards lo that stops
short of it when k > 0 (and lands on lo when k = 0). Above the band, symmetric with -cs.

The path applies the one-period rule each period with that period's forecast. O(1) per decision.
"""


def no_trade_band(mu, sigma, gamma, cost_buy, cost_sell):
    a = gamma * sigma * sigma
    return [(mu - cost_buy) / a, (mu + cost_sell) / a]


def rebalance(x, mu, sigma, gamma, cost_buy, cost_sell, impact):
    a = gamma * sigma * sigma
    lo, hi = (mu - cost_buy) / a, (mu + cost_sell) / a
    if x < lo:
        return (mu - cost_buy + impact * x) / (a + impact)
    if x > hi:
        return (mu + cost_sell + impact * x) / (a + impact)
    return x


def rebalance_path(x0, mus, sigma, gamma, cost_buy, cost_sell, impact):
    x, pos, turnover, cost = x0, [], 0.0, 0.0
    for mu in mus:
        y = rebalance(x, mu, sigma, gamma, cost_buy, cost_sell, impact)
        d = y - x
        turnover += abs(d)
        cost += (cost_buy * d if d > 0 else -cost_sell * d) + 0.5 * impact * d * d
        pos.append(y)
        x = y
    return {"positions": pos, "turnover": turnover, "cost": cost}
