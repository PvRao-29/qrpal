"""Bid-ask bounce and the Roll spread estimator.

Trade price p_t = m + (s / 2) q_t with q_t = +/-1 i.i.d. Then d_t = p_t - p_(t-1) = (s / 2)(q_t - q_(t-1)) and
    Cov(d_t, d_(t-1)) = (s^2 / 4) Cov(q_t - q_(t-1), q_(t-1) - q_(t-2)) = -(s^2 / 4) Var(q_(t-1)) = -s^2 / 4.
Inverting, s = 2 sqrt(-Cov). The sample version uses the mean of the n - 2 products d_t d_(t-1), with no
demeaning (the model says E[d] = 0).

If the efficient price also moves, m_t = m_(t-1) + u_t with sd sigma, the innovations are uncorrelated so the
autocovariance is unchanged, while Var(d) = sigma^2 + s^2 / 2. Hence
    corr = -(s^2 / 4) / (sigma^2 + s^2 / 2).

Time O(n), space O(n).
"""
import math


def bounce_autocov(spread):
    return -spread * spread / 4


def roll_spread(prices):
    n = len(prices)
    if n < 3:
        return None
    d = [prices[i] - prices[i - 1] for i in range(1, n)]
    cov = sum(d[i] * d[i - 1] for i in range(1, n - 1)) / (n - 2)
    if cov >= 0:
        return None
    return 2 * math.sqrt(-cov)


def change_autocorr(spread, sigma):
    var = sigma * sigma + spread * spread / 2
    if var == 0:
        return None
    return bounce_autocov(spread) / var
