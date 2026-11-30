def weighted_mid(bid: float, bid_size: float, ask: float, ask_size: float) -> float:
    """Size-weighted midpoint: each price weighted by the size on the opposite side. None if both sizes are 0."""
    pass


def imbalance(bid_size: float, ask_size: float) -> float:
    """Follow-up: book imbalance (bid_size - ask_size) / (bid_size + ask_size), in [-1, 1]. None if both are 0."""
    pass


def mid_from_imbalance(bid: float, ask: float, imb: float) -> float:
    """Follow-up: the same microprice as weighted_mid, from the two prices and the imbalance only."""
    pass
