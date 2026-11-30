def shrinkage_mse(mu: float, sigma: float, n: int, c: float) -> float:
    """Mean squared error of c * xbar as an estimate of mu (n i.i.d. observations with standard deviation sigma)."""
    pass


def best_shrinkage(mu: float, sigma: float, n: int) -> float:
    """The constant c that minimises shrinkage_mse(mu, sigma, n, c)."""
    pass


def ridge_mse_orthonormal(beta: list, sigma: float, lam: float) -> float:
    """Follow-up: total MSE of the ridge coefficients when each OLS coefficient is N(beta_j, sigma^2)."""
    pass


def best_lambda(beta: list, sigma: float):
    """Follow-up: the lam >= 0 that minimises ridge_mse_orthonormal(beta, sigma, lam); None if every beta_j is 0."""
    pass
