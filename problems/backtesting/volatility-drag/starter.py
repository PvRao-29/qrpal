def annual_vol(returns: list, periods_per_year: float) -> float:
    """Annualised volatility: sample sd (n - 1) times sqrt(periods_per_year); None if fewer than 2 returns."""
    pass


def up_down_net(x: float) -> float:
    """Follow-up: net return of gaining a fraction x and then losing the same fraction x."""
    pass


def geometric_mean_return(returns: list) -> float:
    """Follow-up: constant per-period return with the same final equity; None if empty or any return <= -1."""
    pass


def drag_estimate(mean: float, sd: float) -> float:
    """Follow-up: the approximation mean - sd^2 / 2 to the geometric mean return."""
    pass
