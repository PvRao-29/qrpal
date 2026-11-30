"""Independent oracle for the backtester: an explicit cash-and-units ledger, marked to market, in exact fractions
(inputs read as the decimals they are written as).

Equity = cash + units x price. A trade of d units at price P moves cash by -d P - cost and units by +d, so equity
only falls by the cost. pnl_t is the change in equity from just before the trade at the start of period t to the end
of period t (for the last period, after the close-out at prices[n]). The drawdown is the largest fall over all
pairs of points of the cumulative PnL (with the starting 0), the Sharpe ratio uses the pairwise variance identity.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def backtest(prices, signal, lag, max_position, cost_bps, fixed_cost):
    P = [_q(p) for p in prices]
    n, M, bps, fix = len(P) - 1, _q(max_position), _q(cost_bps) / 10000, _q(fixed_cost)
    cash, units = F(0), F(0)
    pnl, turnover, trades = [], F(0), 0

    def trade(d, price):
        nonlocal cash, units, turnover, trades
        if d == 0:
            return
        notional = abs(d) * price
        cash -= d * price + notional * bps + fix
        units += d
        turnover += notional
        trades += 1

    for t in range(n):
        before = cash + units * P[t]
        s = signal[t - lag] if t >= lag else 0
        target = ((s > 0) - (s < 0)) * M
        trade(target - units, P[t])
        if t == n - 1:
            trade(-units, P[n])
        pnl.append(cash + units * P[t + 1] - before)
    C = [F(0)]
    for x in pnl:
        C.append(C[-1] + x)
    mdd = max([C[i] - C[j] for i in range(len(C)) for j in range(i + 1, len(C))] + [F(0)])
    sharpe = None
    if n >= 2 and max(pnl) != min(pnl):
        mean = sum(pnl) / n
        var = sum((pnl[i] - pnl[j]) ** 2 for i in range(n) for j in range(i + 1, n)) / (n * (n - 1))
        r2 = mean * mean / var
        with localcontext() as c:
            c.prec = 40
            mag = float(D(r2.numerator).sqrt() / D(r2.denominator).sqrt())
        sharpe = mag if mean >= 0 else -mag
    return {"pnl": [float(x) + 0.0 for x in pnl], "total": float(sum(pnl)), "turnover": float(turnover),
            "trades": trades, "max_drawdown": float(mdd), "sharpe": sharpe}


def covers(t):
    return len(t["args"][0]) <= 800
