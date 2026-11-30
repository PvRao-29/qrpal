"""Independent oracle for spread-measures: the definitions in exact arithmetic (inputs read as the decimals they are
written as); realised_from_impact is measured on a concrete trade built to have the given effective spread and
impact (mid 1, a buy at 1 + eff/2 bp, a later mid 1 + impact bp) instead of using the identity."""
from fractions import Fraction as F

BPS = 10000


def _q(x):
    return F(repr(x)) if isinstance(x, float) else F(x)


def _d(side):
    return 1 if side == "B" else -1


def quoted_spread_bps(bid, ask):
    b, a = _q(bid), _q(ask)
    return float((a - b) / ((a + b) / 2) * BPS)


def effective_spread_bps(price, mid, side):
    return float(2 * _d(side) * (_q(price) - _q(mid)) / _q(mid) * BPS)


def realised_spread_bps(price, later_mid, side, mid):
    return float(2 * _d(side) * (_q(price) - _q(later_mid)) / _q(mid) * BPS)


def price_impact_bps(mid, later_mid, side):
    return float(_d(side) * (_q(later_mid) - _q(mid)) / _q(mid) * BPS)


def realised_from_impact(effective_bps, impact_bps):
    m = F(1)
    price = m + _q(effective_bps) / 2 / BPS
    later = m + _q(impact_bps) / BPS
    return float(2 * (price - later) / m * BPS)
