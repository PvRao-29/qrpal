"""Independent oracle for no-trade-region: bisection on the subgradient, no closed form.

U(y) is concave, so its right derivative D(y) = mu - g s^2 y - k (y - x) - (cb if y >= x else -cs) is
non-increasing in y (it jumps down by cb + cs at y = x). The maximiser is the point where D changes sign. The
oracle checks the two one-sided derivatives at y = x (no trade if buying and selling both lose), otherwise it
brackets the root on the side where the derivative points and bisects to adjacent floating-point numbers
(about 1100 halvings at most), using only evaluations of the derivative.

The band edges are found by bisection on x as well: lo is the boundary between starting points from which the
oracle buys and those from which it does not, hi the same for selling.

The path accumulates trades and costs with exact fractions."""
from fractions import Fraction as F


def _deriv(y, x, mu, sigma, gamma, cb, cs, k, side):
    """One-sided derivative of U at y: side +1 is the right derivative, -1 the left."""
    a = gamma * sigma * sigma
    base = mu - a * y - k * (y - x)
    if y > x or (y == x and side > 0):
        return base - cb
    return base + cs


def _bisect(f, lo, hi):
    """Root of a non-increasing f with f(lo) > 0 >= f(hi)."""
    for _ in range(2000):
        mid = lo + (hi - lo) / 2
        if mid <= lo or mid >= hi:
            break
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return lo + (hi - lo) / 2


def rebalance(x, mu, sigma, gamma, cost_buy, cost_sell, impact):
    args = (x, mu, sigma, gamma, cost_buy, cost_sell, impact)
    up = _deriv(x, *args, +1)
    down = _deriv(x, *args, -1)
    if up <= 0 <= down:
        return x
    if up > 0:                                    # buying helps: root to the right of x
        hi = x + 1.0
        while _deriv(hi, *args, +1) > 0:
            hi = x + 2 * (hi - x)
        return _bisect(lambda y: _deriv(y, *args, +1), x, hi)
    lo = x - 1.0
    while _deriv(lo, *args, -1) <= 0:
        lo = x - 2 * (x - lo)
    return _bisect(lambda y: _deriv(y, *args, -1), lo, x)


def no_trade_band(mu, sigma, gamma, cost_buy, cost_sell):
    def trade(x):
        return rebalance(x, mu, sigma, gamma, cost_buy, cost_sell, 0.0) - x
    target = mu / (gamma * sigma * sigma)
    w = 1.0 + abs(target)
    a = target - w
    while trade(a) <= 0:
        a -= w
    lo = _bisect(lambda x: 1.0 if trade(x) > 0 else -1.0, a, target)
    b = target + w
    while trade(b) >= 0:
        b += w
    hi = _bisect(lambda x: 1.0 if trade(x) >= 0 else -1.0, target, b)
    return [lo, hi]


def rebalance_path(x0, mus, sigma, gamma, cost_buy, cost_sell, impact):
    x, pos, turn, cost = x0, [], F(0), F(0)
    for mu in mus:
        y = rebalance(x, mu, sigma, gamma, cost_buy, cost_sell, impact)
        d = F(y) - F(x)
        turn += abs(d)
        cost += (F(cost_buy) * d if d > 0 else -F(cost_sell) * d) + F(impact) * d * d / 2
        pos.append(y)
        x = y
    return {"positions": pos, "turnover": float(turn), "cost": float(cost)}
