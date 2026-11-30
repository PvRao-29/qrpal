def vol_target_weights(returns: list, window: int, target: float, periods_per_year: float, cap: float) -> list:
    """Weight for period t = min(cap, target / annualised sample vol of the `window` returns before t); None if undefined."""
    pass


def scaled_returns(returns: list, window: int, target: float, periods_per_year: float, cap: float) -> list:
    """Follow-up: weight[t] * returns[t], None where the weight is None."""
    pass


def realised_vol(scaled: list, periods_per_year: float) -> float:
    """Follow-up: annualised sample sd of the non-None entries; None if fewer than 2 of them."""
    pass
