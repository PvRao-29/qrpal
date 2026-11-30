"""A single-asset backtest loop with a signal lag, proportional and fixed costs, and a final close-out.

Period t (t = 0 .. n - 1, n = len(prices) - 1) is the move from prices[t] to prices[t + 1]. signal[t] is known
only at the END of period t, so the position held during period t may use signal[t - lag] with lag >= 1:

    position_t = sign(signal[t - lag]) * max_position   (t >= lag),      0   (t < lag)

Going from position_{t-1} to position_t is one trade at prices[t] (position_{-1} = 0). Its cost,
|change| * prices[t] * cost_bps / 10^4 + fixed_cost, is charged to period t. After the last period the position
is closed at prices[n]; that cost is charged to the last period.

    pnl_t = position_t * (prices[t + 1] - prices[t]) - costs charged to period t

Statistics on the net PnL list: total (sum), max drawdown of the cumulative sum (the starting 0 is a peak), and the
per-period Sharpe ratio mean / sample sd.

Time O(n), space O(n) for the PnL list.
"""
import math


def _sign(x):
    return (x > 0) - (x < 0)


def backtest(prices, signal, lag, max_position, cost_bps, fixed_cost):
    n = max(len(prices) - 1, 0)
    rate = cost_bps / 10000.0
    pnl = []
    turnover = 0.0
    trades = 0
    prev = 0
    for t in range(n):
        pos = _sign(signal[t - lag]) * max_position if t >= lag else 0
        cost = 0.0
        if pos != prev:
            notional = abs(pos - prev) * prices[t]
            turnover += notional
            trades += 1
            cost = notional * rate + fixed_cost
        pnl.append(pos * (prices[t + 1] - prices[t]) - cost + 0.0)      # + 0.0 turns -0.0 into 0.0
        prev = pos
    if n > 0 and prev != 0:                       # close out at the final price
        notional = abs(prev) * prices[n]
        turnover += notional
        trades += 1
        pnl[-1] -= notional * rate + fixed_cost

    cum = peak = max_dd = 0.0
    for x in pnl:
        cum += x
        peak = max(peak, cum)
        max_dd = max(max_dd, peak - cum)

    sharpe = None
    if n >= 2 and min(pnl) != max(pnl):
        mean = math.fsum(pnl) / n
        sd = math.sqrt(math.fsum((x - mean) ** 2 for x in pnl) / (n - 1))
        sharpe = mean / sd

    return {"pnl": pnl, "total": math.fsum(pnl), "turnover": turnover, "trades": trades,
            "max_drawdown": max_dd, "sharpe": sharpe}
