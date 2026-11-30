def bootstrap_sharpe_se(returns: list, resamples: list) -> list:
    """[sharpe, bootstrap bias, bootstrap se] from the given resample indices, or None if the returns have no spread."""
    pass


def delta_sharpe_se(returns: list) -> list:
    """Delta-method standard error of the Sharpe ratio from plug-in moments, or None."""
    pass


def sharpe_difference(r1: list, r2: list, resamples: list) -> list:
    """Follow-up: [SR1 - SR2, delta-method se of the difference, paired bootstrap se of the difference], or None."""
    pass
