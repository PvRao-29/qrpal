def frontier_constants(mu: list, cov: list) -> list:
    """[a, b, c, d] of the mean-variance frontier, or None if cov is not positive definite."""
    pass


def frontier_line(mu: list, cov: list) -> dict:
    """{"g": [...], "h": [...]} with the frontier portfolio of mean m equal to g + h * m, or None."""
    pass


def frontier_variance(mu: list, cov: list, target: float) -> float:
    """Smallest variance of a fully invested portfolio with expected return target, or None."""
    pass


def frontier_covariance(mu: list, cov: list, m1: float, m2: float) -> float:
    """Follow-up: covariance between the frontier portfolios with means m1 and m2, or None."""
    pass


def zero_beta_mean(mu: list, cov: list, m: float) -> float:
    """Follow-up: mean of the frontier portfolio uncorrelated with the frontier portfolio of mean m, or None."""
    pass
