def rw_slope_variance(xs: list, sigma: float) -> float:
    """True Var(slope | x) when a Gaussian random walk y (step sd sigma) is regressed on x; None if undefined."""
    pass


def rw_naive_variance(xs: list, sigma: float) -> float:
    """E[the OLS-reported slope variance | x], i.e. E[s^2] / Sxx with s^2 = RSS / (n - 2); None if undefined."""
    pass


def rw_variance_ratio(xs: list) -> float:
    """True slope variance over the expected reported one; None if undefined."""
    pass


def rw_moments(n: int, sigma_x: float, sigma_y: float) -> list:
    """Follow-up: [E[Sxx], E[Sxx^2], E[Sxy^2]] for two independent Gaussian random walks of n points."""
    pass
