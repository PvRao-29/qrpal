def historical_var(returns: list, level: float) -> float:
    """The k-th smallest loss, k = ceil(level * n), as a positive number for a loss; None if empty."""
    pass


def historical_cvar(returns: list, level: float) -> float:
    """Mean of the sorted losses from position k to n (the VaR observation included); None if empty."""
    pass


def normal_var(mean: float, sd: float, z: float) -> float:
    """Follow-up: VaR of a normal return with the given mean and sd; z is the normal quantile of the level."""
    pass


def normal_cvar(mean: float, sd: float, level: float) -> float:
    """Follow-up: expected loss of a normal return given the loss is at least its VaR at this level."""
    pass
