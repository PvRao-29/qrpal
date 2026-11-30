def implied_returns(cov: list, w_mkt: list, delta: float) -> list:
    """Equilibrium expected returns pi that make w_mkt the mean-variance optimum."""
    pass


def bl_posterior(cov: list, w_mkt: list, delta: float, tau: float, P: list, Q: list, omega: list) -> list:
    """Posterior mean of the expected returns given the views (P, Q, omega), or None."""
    pass


def bl_posterior_cov(cov: list, tau: float, P: list, omega: list) -> list:
    """Follow-up: posterior covariance of the expected returns, or None."""
    pass


def view_tilts(cov: list, w_mkt: list, delta: float, tau: float, P: list, Q: list, omega: list) -> list:
    """Follow-up: the k coefficients L with (delta cov)^-1 mu_BL = w_mkt + P' L, or None."""
    pass
