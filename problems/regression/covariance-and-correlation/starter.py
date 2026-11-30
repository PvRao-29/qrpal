def covariance(x: list, y: list) -> float:
    """Sample covariance (divide by n - 1); None if n < 2."""
    pass


def correlation(x: list, y: list) -> float:
    """Sample correlation; None if n < 2 or either series is constant."""
    pass


def corr_after_affine(rho: float, a: float, c: float) -> float:
    """Follow-up: Corr(aX + b, cY + d) given Corr(X, Y) = rho; None if a or c is 0."""
    pass


def cov_after_affine(cov: float, a: float, c: float) -> float:
    """Follow-up: Cov(aX + b, cY + d) given Cov(X, Y) = cov."""
    pass
