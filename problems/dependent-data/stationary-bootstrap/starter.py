def sb_variance(xs: list, p: float) -> float:
    """Exact Var* of the stationary-bootstrap mean (restart probability p, circular); None for an empty list."""
    pass


def sb_capture_ratio(phi: float, p: float) -> float:
    """Follow-up: sum_j (1 - p)^|j| gamma_j / sum_j gamma_j for a stationary AR(1) with coefficient phi."""
    pass


def sb_mean_block_for(phi: float, ratio: float) -> float:
    """Follow-up: smallest mean block length 1/p whose capture ratio is at least `ratio`; None if impossible."""
    pass
