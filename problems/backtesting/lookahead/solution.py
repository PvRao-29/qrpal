"""Lagged sign strategy with transaction costs.

position_t = sign(signal[t - lag]) for t >= lag, else 0. With G = sum of position_t * returns[t] (gross PnL) and
V = sum of |position_t - position_{t-1}| (units traded, starting flat), total net PnL at cost c is G - c * V. So

    turnover = V / n          break-even cost = G / V   (undefined when V = 0)

lag = 0 uses the signal of period t to earn the return of period t: that is the look-ahead version.

Time O(n), space O(n).
"""
import math


def _positions(signal, lag):
    n = len(signal)
    pos = [0] * n
    for t in range(lag, n):
        s = signal[t - lag]
        pos[t] = (s > 0) - (s < 0)
    return pos


def strategy_returns(signal, returns, lag, cost):
    pos = _positions(signal, lag)
    out = []
    prev = 0
    for p, r in zip(pos, returns):
        out.append(p * r - cost * abs(p - prev) + 0.0)      # + 0.0 turns a -0.0 into 0.0
        prev = p
    return out


def _traded(pos):
    return sum(abs(p - q) for p, q in zip(pos, [0] + pos[:-1]))


def turnover(signal, lag):
    pos = _positions(signal, lag)
    return _traded(pos) / len(pos)


def breakeven_cost(signal, returns, lag):
    pos = _positions(signal, lag)
    traded = _traded(pos)
    if traded == 0:
        return None
    return math.fsum(p * r for p, r in zip(pos, returns)) / traded
