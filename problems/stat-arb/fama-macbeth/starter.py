def fama_macbeth(returns: list, exposures: list) -> list:
    """[[lambda_bar for intercept, x_1..x_K], [their Fama-MacBeth t-statistics]]; None if fewer than 2 usable periods."""
    pass


def fama_macbeth_nw(returns: list, exposures: list, lags: int) -> list:
    """Follow-up: the t-statistics with Newey-West standard errors (Bartlett weights, `lags` lags)."""
    pass
