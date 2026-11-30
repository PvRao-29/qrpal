def signal_count(C: list, n_obs: int) -> int:
    """Number of eigenvalues of the correlation matrix C above the Marchenko-Pastur edge for N = len(C), T = n_obs."""
    pass


def clip_correlation(C: list, n_obs: int) -> list:
    """Replace the eigenvalues at or below the edge by their average, rebuild, rescale to a unit diagonal."""
    pass


def clip_correlation_market(C: list, n_obs: int) -> list:
    """Follow-up: the same with the edge scaled by 1 - lambda_max / N."""
    pass
