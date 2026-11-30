def divisor_risk(n: int, d: float, sigma2: float) -> list:
    """[bias, variance, mse] of SS / d as an estimator of sigma2, for n normal observations."""
    pass


def divisor_risk_general(n: int, d: float, sigma2: float, kurtosis: float) -> list:
    """Follow-up: the same for any distribution with the given (non-excess) kurtosis."""
    pass


def best_divisor(n: int, kurtosis: float) -> float:
    """Follow-up: the divisor d that minimises the mean squared error, or None if every d is as good."""
    pass
