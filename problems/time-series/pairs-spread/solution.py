"""Pairs trading: hedge ratio, spread, half-life of the spread, and a rolling signal with no look-ahead.

hedge_ratio: OLS of y on x with an intercept,
    b = sum (x - xbar)(y - ybar) / sum (x - xbar)^2,      a = ybar - b * xbar
spread: the residuals s_t = y_t - a - b x_t (they average to zero and are uncorrelated with x in the sample).

spread_half_life: the AR(1) fit of "Fitting an AR(1)" applied to the spread: regress s_t on s_{t-1} with an
intercept over the n - 1 consecutive pairs, each column with its own mean; half-life = ln 2 / (-ln phi_hat), only
for 0 < phi_hat < 1.

rolling_hedge_signal: at each t >= w - 1 refit (a_t, b_t) on the w points ending at t, z-score today's residual
against the window's residuals (sample sd, divisor w - 1), then step a three-state machine:
    z > entry  -> -1 (spread rich: short y, long b x)       z < -entry -> +1
    otherwise a long exits at z >= 0, a short at z <= 0, and anything else holds.
An undefined z (x flat in the window) means no position. Only data up to t is used for the position held after t.

Time: O(n) for the full-sample functions; the rolling signal refits each window, O(n * w). Space O(n).
"""
import math


def _ols(y, x):
    n = len(x)
    if n < 2 or max(x) == min(x):
        return None
    xbar, ybar = sum(x) / n, sum(y) / n
    sxx = sum((u - xbar) ** 2 for u in x)
    sxy = sum((u - xbar) * (v - ybar) for u, v in zip(x, y))
    b = sxy / sxx
    return ybar - b * xbar, b


def hedge_ratio(y, x):
    f = _ols(y, x)
    return None if f is None else f[1]


def spread(y, x):
    f = _ols(y, x)
    if f is None:
        return None
    a, b = f
    return [v - a - b * u for u, v in zip(x, y)]


def spread_half_life(y, x):
    s = spread(y, x)
    if s is None or len(s) < 3:
        return None
    f = _ols(s[1:], s[:-1])                 # s_t on s_{t-1}: the fit-ar1 regression
    if f is None:
        return None
    phi = f[1]
    if not 0 < phi < 1:
        return None
    return math.log(2) / -math.log(phi)


def _window_z(y, x):
    """z-score of the last residual of the OLS fit on this window; None if undefined."""
    f = _ols(y, x)
    if f is None:
        return None
    a, b = f
    e = [v - a - b * u for u, v in zip(x, y)]
    w = len(e)
    m = sum(e) / w
    var = sum((v - m) ** 2 for v in e) / (w - 1)
    if var <= 0:
        return None
    return (e[-1] - m) / math.sqrt(var)


def rolling_hedge_signal(y, x, window, entry_z):
    n, pos, out = len(y), 0, []
    for t in range(n):
        if t >= window - 1:
            z = _window_z(y[t - window + 1:t + 1], x[t - window + 1:t + 1])
            if z is None:                       # no hedge ratio for this window: do not hold the trade
                pos = 0
            elif z > entry_z:
                pos = -1
            elif z < -entry_z:
                pos = 1
            elif (pos == 1 and z >= 0) or (pos == -1 and z <= 0):
                pos = 0
        out.append(pos)
    return out
