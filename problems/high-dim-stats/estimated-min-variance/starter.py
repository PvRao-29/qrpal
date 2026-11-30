def oos_variance_ratio(n_assets: int, n_obs: int) -> float:
    """E[true variance of the plug-in minimum-variance portfolio] / (true minimum variance), mean estimated."""
    pass


def in_sample_ratio(n_assets: int, n_obs: int) -> float:
    """E[in-sample variance w' S w of the same portfolio] / (true minimum variance)."""
    pass


def oos_variance_ratio_known_mean(n_assets: int, n_obs: int) -> float:
    """Follow-up: the out-of-sample ratio when the mean is known and not estimated."""
    pass


def expected_oos_variance(cov: list, n_obs: int) -> float:
    """Follow-up: the expected true variance of the plug-in portfolio, for the true covariance cov."""
    pass
