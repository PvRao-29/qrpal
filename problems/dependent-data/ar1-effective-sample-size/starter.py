def mean_variance_ar1(phi: float, sigma: float, n: int) -> float:
    """Exact Var(xbar) of n consecutive values of a stationary AR(1) with innovation sd sigma."""
    pass


def effective_sample_size(phi: float, n: int) -> float:
    """n_eff: the number of independent draws whose mean is as precise as the mean of these n values."""
    pass


def ess_ratio_limit(phi: float) -> float:
    """Follow-up: the limit of n_eff / n as n grows."""
    pass


def naive_se_ratio(phi: float, n: int) -> float:
    """Follow-up: sqrt(Var(xbar) / (E[s^2] / n)); None if n == 1."""
    pass
