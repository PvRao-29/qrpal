"""Independent oracle for mm-ledger: replay the tape with per-contract inventory (FIFO lots), exact.

Every contract the market maker sold is a short lot at its price, every contract bought a long lot; opposite lots
are matched first in first out, and the P&L is the realised P&L of the matched pairs plus each open lot marked at the
settlement value (not cash + position x value). Breakeven is found by bisection on that P&L as a function of the
settlement value; the skewed quote is centre +- width / 2 with the centre at theo - skew x position.
"""
from collections import deque
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _num(v):
    return int(v) if v.denominator == 1 else float(v)


def _pnl(trades, value):
    lots, realised, cash = deque(), F(0), F(0)        # lots: (sign, price) for one contract each
    for side, price, qty in trades:
        p, s = _q(price), (-1 if side == "B" else 1)  # customer buys -> we go short one per contract
        cash += -s * p * qty
        for _ in range(int(qty)):
            if lots and lots[0][0] == -s:
                os_, op = lots.popleft()
                realised += (p - op) if os_ == 1 else (op - p)
            else:
                lots.append((s, p))
    open_pnl = sum((value - op) if os_ == 1 else (op - value) for os_, op in lots)
    position = sum(os_ for os_, _ in lots)
    return position, cash, realised + open_pnl


def settle(trades, value):
    pos, cash, pnl = _pnl(trades, _q(value))
    return [pos, _num(cash), _num(pnl)]


def breakeven(trades):
    pos = _pnl(trades, F(0))[0]
    if pos == 0:
        return None
    f = lambda v: _pnl(trades, v)[2]
    lo, hi = F(-10 ** 12), F(10 ** 12)
    up = f(hi) > f(lo)
    for _ in range(200):
        mid = (lo + hi) / 2
        if (f(mid) < 0) == up:
            lo = mid
        else:
            hi = mid
    return float((lo + hi) / 2)


def skewed_quote(theo, width, position, skew):
    c = _q(theo) - _q(skew) * _q(position)
    return [float(c - _q(width) / 2), float(c + _q(width) / 2)]
