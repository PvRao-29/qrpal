def fill(levels: list, qty: float) -> list:
    """[average_price, filled_qty] for an order sweeping levels [[price, size], ...] (best first). [None, 0] if nothing fills."""
    pass


def slippage_bps(levels: list, qty: float, mid: float) -> float:
    """Follow-up: cost of the fill versus mid in basis points, positive = worse for you. None if nothing fills."""
    pass


def max_qty_within(levels: list, limit_bps: float, mid: float) -> float:
    """Follow-up: the largest (possibly fractional) quantity whose average fill price stays within limit_bps of mid."""
    pass
