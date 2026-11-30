def james_stein(x: list, sigma2: float) -> list:
    """James-Stein estimate of the p means from one observation x ~ N(theta, sigma2 I), shrinking towards 0."""
    pass


def james_stein_plus(x: list, sigma2: float) -> list:
    """The positive-part version: the shrinkage factor is clipped at zero."""
    pass


def james_stein_to_mean(x: list, sigma2: float) -> list:
    """Follow-up: positive-part James-Stein towards the grand mean of x."""
    pass
