def quoted_spread_bps(bid: float, ask: float) -> float:
    """Ask minus bid, in basis points of the mid."""
    pass


def effective_spread_bps(price: float, mid: float, side: str) -> float:
    """Twice the signed distance of the trade price from the mid at the time, in basis points of that mid."""
    pass


def realised_spread_bps(price: float, later_mid: float, side: str, mid: float) -> float:
    """Twice the signed distance of the trade price from the LATER mid, in basis points of the original mid."""
    pass


def price_impact_bps(mid: float, later_mid: float, side: str) -> float:
    """Follow-up: how far the mid moved in the aggressor's direction, in basis points of the original mid."""
    pass


def realised_from_impact(effective_bps: float, impact_bps: float) -> float:
    """Follow-up: the realised spread of a trade, given its effective spread and its price impact (all in bp)."""
    pass
