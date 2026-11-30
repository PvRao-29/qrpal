def autocorr(xs: list, lag: int) -> float:
    """Sample autocorrelation at the given lag (overall mean, full-sample denominator); None if undefined."""
    pass


def variance_ratio(rho: float, k: int) -> float:
    """Follow-up: Var(sum of k consecutive returns) / (k * v) when the lag-j autocorrelation is rho^j."""
    pass


def annualised_vol(daily_vol: float, rho: float, k: int) -> float:
    """Follow-up: standard deviation of the k-period return under the same autocorrelation."""
    pass
