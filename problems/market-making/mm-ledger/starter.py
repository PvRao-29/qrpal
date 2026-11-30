def settle(trades: list, value: float) -> list:
    """[position, cash, pnl] after trades [side, price, qty]; side "B" = customer bought from you, "S" = sold to you."""
    pass


def breakeven(trades: list) -> float:
    """Follow-up: the settlement value at which pnl is 0, or None if the final position is flat."""
    pass


def skewed_quote(theo: float, width: float, position: float, skew: float) -> list:
    """Follow-up: [bid, ask] of the given width, centred on theo - skew * position."""
    pass
