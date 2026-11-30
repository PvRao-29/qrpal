import math


def uniform_expected_max(c: float) -> float:
    """E[max(U, c)] for U uniform on (0, 1) and any real c."""
    pass


def uniform_expected_abs(c: float) -> float:
    """E|U - c| for U uniform on (0, 1) and any real c."""
    pass


def exp_expected_min(lam: float, t: float) -> float:
    """E[min(X, t)] for X exponential with rate lam, t >= 0."""
    pass


def expected_from_survival(times: list, survival: list) -> float:
    """Follow-up: E[X] for X >= 0 whose survival function P(X > x) is the given staircase."""
    pass
