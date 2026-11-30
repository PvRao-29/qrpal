def normal_interval_coverage(n: int, z: float) -> float:
    """Exact coverage of x_bar +- z s / sqrt(n) for n iid normal observations, or None if n < 2."""
    pass


def t_critical(n: int, level: float) -> float:
    """The multiplier c giving x_bar +- c s / sqrt(n) exact coverage `level` (normal data), or None if n < 2."""
    pass


def min_n_for_coverage(z: float, target: float) -> int:
    """Follow-up: smallest n >= 2 whose coverage with multiplier z is at least target, or None."""
    pass
