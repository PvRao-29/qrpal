def overlap_sum_variance(T: int, h: int, sigma: float) -> float:
    """Var of the sum of all T - h + 1 overlapping h-period returns (i.i.d. daily returns, sd sigma); None if h > T."""
    pass


def overlap_variance_factor(T: int, h: int) -> float:
    """Var(mean of the overlapping returns) / (Var(one h-period return) / (T - h + 1)); None if h > T."""
    pass


def hansen_hodrick_se(r: list, h: int) -> float:
    """Follow-up: Hansen-Hodrick standard error of the mean overlapping h-period return; None if undefined."""
    pass
