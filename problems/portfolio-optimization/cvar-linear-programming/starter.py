def portfolio_cvar(weights: list, returns: list, beta: float) -> float:
    """CVaR at level beta of the portfolio's loss over the equally likely scenarios."""
    pass


def min_cvar(returns: list, beta: float) -> dict:
    """{"cvar", "weights"}: the long-only, fully invested portfolio with the smallest CVaR."""
    pass


def min_cvar_target(returns: list, beta: float, target: float) -> dict:
    """Follow-up: the same with mean scenario return at least target, or None if impossible."""
    pass
