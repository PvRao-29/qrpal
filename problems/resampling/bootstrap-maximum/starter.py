def atom_at_max(n: int, c: int) -> float:
    """P*(resample max = sample max) when the max value appears c times among n observations."""
    pass


def bootstrap_max_moments(xs: list) -> list:
    """[bias, se] of the exact bootstrap distribution of the resample maximum."""
    pass


def m_out_of_n_size(n: int, target: float) -> int:
    """Follow-up: largest m >= 1 with P*(max of m draws = sample max) <= target, or None."""
    pass


def basic_interval_coverage(n: int, alpha: float) -> float:
    """Follow-up: exact coverage of the exact-bootstrap basic interval for theta, data iid U(0, theta)."""
    pass
