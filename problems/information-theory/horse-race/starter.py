def doubling_rate(p: list, odds: list, bets: list) -> float:
    """Expected log2 wealth growth per race; cash = 1 - sum(bets) is kept. None if it is minus infinity."""
    pass


def max_rate_fully_invested(p: list, odds: list) -> float:
    """The largest doubling rate (bits) over bets with sum(bets) = 1 (no cash kept)."""
    pass


def rate_shortfall(p: list, odds: list, bets: list) -> float:
    """max_rate_fully_invested(p, odds) - doubling_rate(p, odds, bets) for fully invested bets; None if infinite."""
    pass


def kelly_race(p: list, odds: list) -> list:
    """Follow-up: the growth-optimal [cash, b_1, ..., b_m] when keeping cash is allowed."""
    pass
