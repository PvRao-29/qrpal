def fit_ar1(xs: list) -> list:
    """[c_hat, phi_hat] from the OLS regression of x_t on x_{t-1} with an intercept; None if undefined."""
    pass


def residual_sd(xs: list) -> float:
    """Follow-up: residual standard deviation of that regression, divisor (number of pairs - 2); None if undefined."""
    pass


def mean_reversion_t(xs: list) -> float:
    """Follow-up: (phi_hat - 1) / se(phi_hat); None if undefined."""
    pass
