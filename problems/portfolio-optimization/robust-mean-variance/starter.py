def worst_case_mean(weights: list, mu_hat: list, omega: list, kappa: float) -> float:
    """The smallest expected return of the portfolio over the uncertainty ellipsoid."""
    pass


def robust_weights(mu_hat: list, cov: list, omega: list, gamma: float, kappa: float) -> list:
    """Fully invested weights maximising worst-case mean minus (gamma / 2) variance."""
    pass


def robust_weights_unbudgeted(mu_hat: list, cov: list, omega: list, gamma: float, kappa: float) -> list:
    """Follow-up: the same without the budget constraint (the rest in cash)."""
    pass
