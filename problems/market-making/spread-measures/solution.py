"""Quoted, effective and realised spread, and the price impact that separates the last two.

Sign every trade by its aggressor: d = +1 for a buyer-initiated trade ("B"), d = -1 for a seller-initiated one
("S"). With m the mid when the trade happened, m' the mid some time later, and everything in basis points of m:

    quoted    = (ask - bid) / m             what a round trip at the quotes would cost
    effective = 2 d (price - m) / m         what a round trip at this trade's price costs the aggressor
    realised  = 2 d (price - m') / m        what the liquidity provider has kept once the mid has moved
    impact    =   d (m' - m) / m            how far the mid moved in the aggressor's direction

Adding and subtracting m' in the effective spread gives the identity

    effective = realised + 2 * impact.

Time O(1), space O(1).
"""
BPS = 1e4


def _sign(side):
    return 1.0 if side == "B" else -1.0


def quoted_spread_bps(bid, ask):
    mid = (bid + ask) / 2
    return (ask - bid) / mid * BPS


def effective_spread_bps(price, mid, side):
    return 2 * _sign(side) * (price - mid) / mid * BPS


def realised_spread_bps(price, later_mid, side, mid):
    return 2 * _sign(side) * (price - later_mid) / mid * BPS


def price_impact_bps(mid, later_mid, side):
    return _sign(side) * (later_mid - mid) / mid * BPS


def realised_from_impact(effective_bps, impact_bps):
    return effective_bps - 2 * impact_bps
