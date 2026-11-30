"""Independent oracle for returns-and-lags: exact differences (P_t - P_{t-1}) / P_{t-1} in fractions, log returns as
60-digit logarithms of the exact ratio, lags by padding with None and truncating, forward returns from exact
differences."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def simple_returns(prices):
    P = [_q(p) for p in prices]
    return [None] + [float((P[t] - P[t - 1]) / P[t - 1]) for t in range(1, len(P))] if P else []


def log_returns(prices):
    P = [_q(p) for p in prices]
    with localcontext() as c:
        c.prec = 60
        out = [None]
        for t in range(1, len(P)):
            r = P[t] / P[t - 1]
            out.append(float((D(r.numerator) / D(r.denominator)).ln()))
        return out if P else []


def lagged(xs, k):
    return ([None] * k + list(xs))[:len(xs)]


def forward_returns(prices, h):
    P = [_q(p) for p in prices]
    return [float((P[t + h] - P[t]) / P[t]) if t + h < len(P) else None for t in range(len(P))]
