def count_bets(positions: list) -> int:
    """Number of bets: maximal runs of consecutive periods with the same non-zero sign of position."""
    pass


def average_holding(positions: list) -> float:
    """Mean bet length in periods; None if there are no bets."""
    pass


def ratio_of_longs(positions: list) -> float:
    """Fraction of bets that are long; None if there are no bets."""
    pass


def hit_ratio(positions: list, returns: list) -> float:
    """Follow-up: fraction of bets with strictly positive total PnL; None if there are no bets."""
    pass


def returns_concentration(returns: list) -> float:
    """Follow-up: normalised Herfindahl index of the positive returns; None if fewer than 2 are positive."""
    pass
