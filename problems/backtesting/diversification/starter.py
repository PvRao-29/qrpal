def portfolio_vol(weights: list, vols: list, corr: list) -> float:
    """Volatility of the portfolio sum(w_i * R_i) given asset volatilities and the full correlation matrix."""
    pass


def equal_weight_variance(var: float, rho: float, n: int) -> float:
    """Variance of the equal-weight average of n strategies with common variance and pairwise correlation rho."""
    pass


def combined_sharpe(sharpe: float, rho: float, n: int) -> float:
    """Follow-up: Sharpe of the equal-weight average of n strategies with the same Sharpe and correlation rho."""
    pass


def strategies_needed(rho: float, target: float) -> int:
    """Follow-up: smallest n with equal-weight variance <= (1 + target) * (the n -> infinity floor); None if rho == 0."""
    pass


def min_var_weight(s1: float, s2: float, rho: float) -> float:
    """Follow-up: weight on asset 1 in the fully invested two-asset minimum-variance portfolio; None if undefined."""
    pass
