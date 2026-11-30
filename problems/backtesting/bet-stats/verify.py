"""Independent oracle for bet-stats: bets as maximal runs of one non-zero side (itertools.groupby on the sign), PnL
per bet summed exactly with inputs read as the decimals they are written as (so a bet that nets exactly zero is
not a win by rounding), and the concentration index exactly."""
from fractions import Fraction as F
from itertools import groupby


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _bets(positions, returns=None):
    out, t = [], 0
    for side, grp in groupby(positions, key=lambda p: (p > 0) - (p < 0)):
        idx = list(range(t, t + len(list(grp))))
        t += len(idx)
        if side != 0:
            pnl = sum(_q(positions[i]) * _q(returns[i]) for i in idx) if returns is not None else F(0)
            out.append((side, len(idx), pnl))
    return out


def count_bets(positions):
    return len(_bets(positions))


def average_holding(positions):
    b = _bets(positions)
    return None if not b else float(F(sum(x[1] for x in b), len(b)))


def ratio_of_longs(positions):
    b = _bets(positions)
    return None if not b else float(F(sum(1 for x in b if x[0] > 0), len(b)))


def hit_ratio(positions, returns):
    b = _bets(positions, returns)
    return None if not b else float(F(sum(1 for x in b if x[2] > 0), len(b)))


def returns_concentration(returns):
    pos = [_q(r) for r in returns if r > 0]
    T = len(pos)
    if T < 2:
        return None
    total = sum(pos)
    hhi = sum((r / total) ** 2 for r in pos)
    return float((hhi - F(1, T)) / (1 - F(1, T)))
