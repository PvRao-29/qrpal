def hy_cov(times_a: list, prices_a: list, times_b: list, prices_b: list) -> float:
    """Hayashi-Yoshida covariance: products of increments whose intervals overlap, summed. O(n + m)."""
    pass


def hy_corr(times_a: list, prices_a: list, times_b: list, prices_b: list) -> float:
    """HY covariance over the square root of the two realised variances; None if either is zero."""
    pass


def previous_tick_cov(times_a: list, prices_a: list, times_b: list, prices_b: list, grid: list) -> float:
    """Follow-up: realised covariance of previous-tick prices sampled on the grid."""
    pass
