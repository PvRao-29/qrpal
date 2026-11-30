def ou_mle(xs: list, dt: float) -> list:
    """[mu, kappa, sigma]: exact maximum likelihood estimates, conditional on the first value; None if undefined."""
    pass


def ou_loglik(xs: list, dt: float, mu: float, kappa: float, sigma: float) -> float:
    """Exact log-likelihood of x_1..x_{n-1} given x_0 under the OU transition density."""
    pass


def ou_mle_known_mean(xs: list, dt: float, mu: float) -> list:
    """Follow-up: [kappa, sigma] when the long-run mean mu is known; None if undefined."""
    pass
