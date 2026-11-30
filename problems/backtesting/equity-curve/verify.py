"""Independent oracle for equity-curve: compounding in exact fractions; the CAGR by bisection on
(1 + g)^(n / P) = E_n in 50-digit decimals; P&L as exact position x price-change products."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _curve(returns):
    e, out = F(1), []
    for r in returns:
        e *= 1 + F(r)
        out.append(e)
    return out


def equity_curve(returns):
    return [float(v) for v in _curve(returns)]


def total_return(returns):
    c = _curve(returns)
    return float((c[-1] if c else F(1)) - 1)


def cagr(returns, periods_per_year):
    n = len(returns)
    if n == 0 or min(returns) <= -1:
        return None
    E = _curve(returns)[-1]
    with localcontext() as c:
        c.prec = 50
        target = (D(E.numerator) / D(E.denominator)).ln()
        years = D(n) / D(repr(float(periods_per_year)))
        lo, hi = D("-0.999999999999"), D(1)
        while years * (1 + hi).ln() < target:
            hi *= 2
        for _ in range(250):
            mid = (lo + hi) / 2
            if years * (1 + mid).ln() < target:
                lo = mid
            else:
                hi = mid
        return float((lo + hi) / 2)


def pnl_from_positions(positions, prices):
    out = []
    for t in range(len(positions)):
        v = F(positions[t]) * (F(prices[t + 1]) - F(prices[t]))
        out.append(int(v) if v.denominator == 1 and all(isinstance(x, int) for x in (positions[t], prices[t], prices[t + 1])) else float(v))
    return out
