"""Equity curve, total return and CAGR; additive PnL from unit positions.

Simple returns compound: E_t = E_{t-1} * (1 + r_t), E_0 = 1. The total return is E_n - 1. A record of n returns
at P periods per year spans n / P years, so the constant annual rate g with (1 + g)^(n / P) = E_n is

    CAGR = E_n^(P / n) - 1

(undefined once the equity has touched zero or gone negative, i.e. if any return is <= -1).

Unit accounting does not compound: pnl_t = position_t * (price_{t+1} - price_t), and the total is the sum.

Time O(n), space O(n) for the lists returned.
"""


def equity_curve(returns):
    out, e = [], 1.0
    for r in returns:
        e *= 1.0 + r
        out.append(e)
    return out


def total_return(returns):
    e = 1.0
    for r in returns:
        e *= 1.0 + r
    return e - 1.0


def cagr(returns, periods_per_year):
    n = len(returns)
    if n == 0 or min(returns) <= -1:
        return None
    e = 1.0
    for r in returns:
        e *= 1.0 + r
    return e ** (periods_per_year / n) - 1.0


def pnl_from_positions(positions, prices):
    return [positions[t] * (prices[t + 1] - prices[t]) for t in range(len(positions))]
