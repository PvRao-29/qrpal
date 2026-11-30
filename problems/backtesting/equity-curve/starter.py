def equity_curve(returns: list) -> list:
    """Compounded equity after each period, starting from 1.0 (the starting value is not in the list)."""
    pass


def total_return(returns: list) -> float:
    """Final equity minus 1; 0.0 for an empty list."""
    pass


def cagr(returns: list, periods_per_year: float) -> float:
    """Compound annual growth rate; None if the list is empty or any return is <= -1."""
    pass


def pnl_from_positions(positions: list, prices: list) -> list:
    """Follow-up: per-period PnL of holding positions[t] units from prices[t] to prices[t + 1]."""
    pass
