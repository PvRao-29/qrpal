def pca_factor_cov(S: list, k: int) -> list:
    """Top-k principal components of S plus diagonal specific variances: B + D, an N x N list of rows."""
    pass


def pca_factor_precision(S: list, k: int) -> list:
    """The inverse of the factor covariance, by Woodbury; None if a specific variance is zero."""
    pass


def pca_factor_logdet(S: list, k: int) -> float:
    """Follow-up: log det of the factor covariance; None if a specific variance is zero."""
    pass
