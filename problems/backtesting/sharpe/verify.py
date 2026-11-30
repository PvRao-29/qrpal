"""Independent oracle for sharpe, in exact arithmetic with inputs read as the decimals they are written as.

Mean and sample variance exact (variance by the pairwise identity); the ratio's square root at 40 digits, with
sqrt(P) folded in exactly: SR = mean sqrt(P) / s = sign(mean) sqrt(mean^2 P / s^2). Active returns are exact
differences, so "all active returns equal" is decided exactly. years_needed solves sqrt(T) SR = t for T.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _sr(R, P):
    n = len(R)
    if n < 2 or max(R) == min(R):
        return None
    mean = sum(R) / n
    var = sum((R[i] - R[j]) ** 2 for i in range(n) for j in range(i + 1, n)) / (n * (n - 1))
    s2 = mean * mean * P / var
    with localcontext() as c:
        c.prec = 40
        mag = float(D(s2.numerator).sqrt() / D(s2.denominator).sqrt())
    return mag if mean >= 0 else -mag


def sharpe(returns, periods_per_year):
    return _sr([_q(r) for r in returns], _q(periods_per_year))


def information_ratio(portfolio, benchmark, periods_per_year):
    return _sr([_q(p) - _q(b) for p, b in zip(portfolio, benchmark)], _q(periods_per_year))


def years_needed(annual_sharpe, t_stat):
    if annual_sharpe <= 0:
        return None
    return float((_q(t_stat) / _q(annual_sharpe)) ** 2)


def covers(t):
    return t["call"] == "years_needed" or len(t["args"][0]) <= 1500
