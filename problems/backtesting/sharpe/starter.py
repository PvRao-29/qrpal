def sharpe(returns: list, periods_per_year: float) -> float:
    """Annualised Sharpe ratio of per-period excess returns (sample sd, n - 1); None if undefined."""
    pass


def information_ratio(portfolio: list, benchmark: list, periods_per_year: float) -> float:
    """Follow-up: annualised Sharpe ratio of the active returns portfolio[t] - benchmark[t]; None if undefined."""
    pass


def years_needed(annual_sharpe: float, t_stat: float) -> float:
    """Follow-up: years of data for a strategy with this annualised Sharpe to reach the given t-statistic."""
    pass
