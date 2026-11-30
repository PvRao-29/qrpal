def sims_needed(p: float, eps: float, z: float) -> int:
    """Smallest n >= 1 with z * sqrt(p (1 - p) / n) <= eps."""
    pass


def sims_needed_relative(p: float, rel: float, z: float) -> int:
    """Smallest n >= 1 with z * sqrt(p (1 - p) / n) <= rel * p, or None if p == 0."""
    pass


def sims_needed_difference(sd1: float, sd2: float, rho: float, eps: float, z: float) -> list:
    """Follow-up: [paths needed with independent random numbers, paths needed with common random numbers]."""
    pass
