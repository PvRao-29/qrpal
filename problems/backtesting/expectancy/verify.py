"""Independent oracle for expectancy: the bet as a two-point distribution (+avg_win w.p. p, -avg_loss otherwise).

Mean and E[X^2] - mean^2 exactly (inputs read as the decimals they are written as); the breakeven hit rate by
bisection on the expectancy in 50-digit decimals; Sharpe ratios as signed square roots of exact ratios.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _moments(p, w, l):
    p, w, l = _q(p), _q(w), _q(l)
    mean = p * w + (1 - p) * (-l)
    second = p * w * w + (1 - p) * l * l
    return mean, second - mean * mean


def expectancy(p, avg_win, avg_loss):
    return float(_moments(p, avg_win, avg_loss)[0])


def breakeven_hit_rate(avg_win, avg_loss):
    with localcontext() as c:
        c.prec = 50
        w, l = D(repr(float(avg_win))), D(repr(float(avg_loss)))
        lo, hi = D(0), D(1)
        for _ in range(200):
            mid = (lo + hi) / 2
            if mid * w - (1 - mid) * l < 0:
                lo = mid
            else:
                hi = mid
        return float((lo + hi) / 2)


def _signed_sqrt(mean, ratio):
    with localcontext() as c:
        c.prec = 40
        mag = float(D(ratio.numerator).sqrt() / D(ratio.denominator).sqrt())
    return mag if mean >= 0 else -mag


def sharpe_per_bet(p, avg_win, avg_loss):
    mean, var = _moments(p, avg_win, avg_loss)
    if var == 0:
        return None
    return _signed_sqrt(mean, mean * mean / var)


def annual_sharpe_from_bets(p, avg_win, avg_loss, bets_per_year):
    mean, var = _moments(p, avg_win, avg_loss)
    if var == 0:
        return None
    return _signed_sqrt(mean, mean * mean * _q(bets_per_year) / var)
