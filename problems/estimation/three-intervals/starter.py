def wald_interval(k: int, n: int, z: float) -> list:
    """[lo, hi]: p_hat +- z sqrt(p_hat (1 - p_hat) / n), not clipped."""
    pass


def score_interval(k: int, n: int, z: float) -> list:
    """[lo, hi]: every p with |p_hat - p| <= z sqrt(p (1 - p) / n)."""
    pass


def lr_interval(k: int, n: int, z: float) -> list:
    """Follow-up: [lo, hi]: every p whose binomial log-likelihood is within z^2 / 2 of the maximum."""
    pass
