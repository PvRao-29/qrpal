"""Bet statistics from a position series.

One pass splits the positions into bets: a new bet starts whenever the sign of the position is non-zero and
differs from the sign in the previous period (the sign before the first period is 0). Each bet records its side,
its length and, when returns are given, its PnL (sum of position * return). Then

    count = number of bets          average holding = total periods in bets / count
    ratio of longs = long bets / count          hit ratio = bets with PnL > 0 / count

Concentration: with w_t = r_t / sum(r) over the T positive returns, sum w_t^2 lies between 1/T (all equal) and 1
(one return is everything), so (sum w_t^2 - 1/T) / (1 - 1/T) rescales it to [0, 1].

Time O(n), space O(number of bets).
"""
import math


def _bets(positions, returns=None):
    """List of [side, length, pnl] for each bet, in time order."""
    bets = []
    prev = 0
    for t, p in enumerate(positions):
        side = (p > 0) - (p < 0)
        if side != 0:
            if side != prev:
                bets.append([side, 0, 0.0])
            bets[-1][1] += 1
            if returns is not None:
                bets[-1][2] += p * returns[t]
        prev = side
    return bets


def count_bets(positions):
    return len(_bets(positions))


def average_holding(positions):
    bets = _bets(positions)
    if not bets:
        return None
    return sum(b[1] for b in bets) / len(bets)


def ratio_of_longs(positions):
    bets = _bets(positions)
    if not bets:
        return None
    return sum(1 for b in bets if b[0] > 0) / len(bets)


def hit_ratio(positions, returns):
    bets = _bets(positions, returns)
    if not bets:
        return None
    return sum(1 for b in bets if b[2] > 0) / len(bets)


def returns_concentration(returns):
    pos = [r for r in returns if r > 0]
    T = len(pos)
    if T < 2:
        return None
    total = math.fsum(pos)
    hhi = math.fsum((r / total) ** 2 for r in pos)
    return (hhi - 1.0 / T) / (1.0 - 1.0 / T)
