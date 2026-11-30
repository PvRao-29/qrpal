def ratio_se(mx: float, my: float, vx: float, vy: float, cxy: float, n: int) -> float:
    """Delta-method standard error of mean(x) / mean(y) from n iid pairs, or None if my == 0."""
    pass


def ratio_se_from_data(xs: list, ys: list) -> float:
    """The same standard error with the plug-in sample moments, or None (fewer than 2 pairs, or mean(y) == 0)."""
    pass


def ratio_bias(mx: float, my: float, vx: float, vy: float, cxy: float, n: int) -> float:
    """Follow-up: the second-order approximation to E[mean(x) / mean(y)] - mx / my, or None if my == 0."""
    pass
