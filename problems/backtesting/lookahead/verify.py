"""Independent oracle for lookahead: positions by shifting the sign series (padding with zeros), net PnL exactly
(inputs read as the decimals they are written as), and the break-even cost by bisection on the total net PnL as a
function of the cost (it decreases in the cost whenever the strategy trades), not gross / traded."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _pos(signal, lag):
    signs = [(s > 0) - (s < 0) for s in signal]
    return ([0] * lag + signs)[:len(signal)]


def _net(pos, returns, cost):
    prev, out = 0, []
    for p, r in zip(pos, returns):
        out.append(p * _q(r) - cost * abs(p - prev))
        prev = p
    return out


def strategy_returns(signal, returns, lag, cost):
    return [float(v) + 0.0 for v in _net(_pos(signal, lag), returns, _q(cost))]


def turnover(signal, lag):
    pos = _pos(signal, lag)
    return float(F(sum(abs(p - q) for p, q in zip(pos, [0] + pos[:-1])), len(pos)))


def breakeven_cost(signal, returns, lag):
    pos = _pos(signal, lag)
    if all(p == q for p, q in zip(pos, [0] + pos[:-1])):
        return None
    total = lambda c: sum(_net(pos, returns, c))
    with localcontext() as ctx:
        ctx.prec = 60
        lo, hi = F(-10), F(10)
        for _ in range(200):
            mid = (lo + hi) / 2
            if total(mid) > 0:
                lo = mid
            else:
                hi = mid
        return float((lo + hi) / 2)
