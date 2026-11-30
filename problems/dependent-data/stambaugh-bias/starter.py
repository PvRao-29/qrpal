def stambaugh_bias(rho: float, sigma_uv: float, sigma_v: float, T: int) -> float:
    """First-order bias E[bhat] - beta of the predictive-regression slope (use Kendall's -(1 + 3 rho)/T)."""
    pass


def exact_slope_bias(rho: float, gamma: float, T: int) -> float:
    """Exact E[bhat] - beta in the +-1 shock model started at x_0 = 0."""
    pass


def predictive_regression(r: list, x: list) -> list:
    """Follow-up: [bhat, rhohat, gammahat, corrected bhat] from returns r_1..r_T and predictor x_0..x_T; None if undefined."""
    pass
