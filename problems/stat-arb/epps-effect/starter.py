def expected_overlap(pa: float, pb: float, k: int) -> float:
    """E[r_a r_b] / rho for previous-tick returns over k steps: the expected number of shared latent steps."""
    pass


def epps_correlation(rho: float, pa: float, pb: float, k: int) -> float:
    """E[realised covariance] / sqrt(E[realised var a] E[realised var b]) at sampling interval k."""
    pass


def sampling_for(pa: float, pb: float, frac: float) -> int:
    """Follow-up: the smallest k at which epps_correlation reaches frac * rho."""
    pass
