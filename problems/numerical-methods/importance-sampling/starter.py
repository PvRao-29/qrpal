import math


def is_estimate(c: float, theta: float, zs: list) -> float:
    """Importance-sampling estimate of P(Z > c) from X_i = theta + z_i ~ N(theta, 1)."""
    pass


def is_relative_variance(c: float, theta: float) -> float:
    """Exact variance of one importance-sampling term divided by P(Z > c)^2."""
    pass


def optimal_theta(c: float) -> float:
    """Follow-up: the shift theta >= 0 that minimises is_relative_variance(c, theta), within 1e-9."""
    pass
