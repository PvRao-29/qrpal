def wald_coverage(n: int, p: float, z: float) -> float:
    """Exact probability that the Wald interval from Binomial(n, p) data contains p."""
    pass


def worst_wald_coverage(n: int, z: float, p_lo: float, p_hi: float) -> float:
    """The infimum of wald_coverage(n, p, z) over p in [p_lo, p_hi]."""
    pass


def score_coverage(n: int, p: float, z: float) -> float:
    """Follow-up: exact coverage of the score (Wilson) interval."""
    pass
