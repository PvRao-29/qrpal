def kl_normal(mu1: float, sigma1: float, mu2: float, sigma2: float) -> float:
    """D( N(mu1, sigma1^2) || N(mu2, sigma2^2) ) in nats."""
    pass


def kl_diag_normal(mu1: list, sigma1: list, mu2: list, sigma2: list) -> float:
    """KL in nats between two multivariate normals with independent coordinates (standard deviations given)."""
    pass


def kl_mvn(mu1: list, cov1: list, mu2: list, cov2: list) -> float:
    """Follow-up: KL in nats between N(mu1, cov1) and N(mu2, cov2), full covariance matrices."""
    pass
