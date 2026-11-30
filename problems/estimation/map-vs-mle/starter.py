def map_normal(xs: list, sigma2: float, m0: float, tau2: float) -> float:
    """MAP estimate of a normal mean (known variance sigma2) under a N(m0, tau2) prior."""
    pass


def map_risk(mu: float, n: int, sigma2: float, m0: float, tau2: float) -> list:
    """Follow-up: [bias, variance, mse] of that MAP estimate when the true mean is mu."""
    pass


def map_laplace(xs: list, sigma2: float, m0: float, b: float) -> float:
    """Follow-up: MAP estimate of a normal mean under a Laplace prior centred at m0 with scale b."""
    pass
