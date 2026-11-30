def hedge_error(path: list, sigma: float, T: float) -> float:
    """Hedging error at T of the short power contract hedged along the given path."""
    pass


def hedge_error_sd(S0: float, sigma: float, T: float, N: int) -> float:
    """Exact standard deviation of the hedging error with N equally spaced rebalances."""
    pass


def steps_needed(S0: float, sigma: float, T: float, target: float) -> int:
    """Follow-up: the smallest N with hedge_error_sd <= target."""
    pass
