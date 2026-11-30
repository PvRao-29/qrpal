def ols(X: list, y: list) -> dict:
    """OLS of y on the columns of X plus an intercept (first coefficient).
    Returns {"beta", "se", "t", "r2", "sigma2"}, or None if n <= p or the design is singular."""
    pass


def prediction_se(X: list, y: list, x0: list) -> list:
    """Follow-up: [se of the fitted mean at x0, se of the forecast error for a new observation at x0]."""
    pass
