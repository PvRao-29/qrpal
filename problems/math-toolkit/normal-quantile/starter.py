import math


def normal_cdf(x: float) -> float:
    """P(Z <= x) for a standard normal Z, with small relative error even far in the lower tail."""
    pass


def normal_quantile(p: float) -> float:
    """The z with normal_cdf(z) = p, to an absolute error below 1e-9, for p from 1e-20 to 1 - 1e-15."""
    pass


def two_sided_z(confidence: float) -> float:
    """Follow-up: the z with P(|Z| <= z) = confidence."""
    pass


def prob_within(k: float) -> float:
    """Follow-up: P(|Z| <= k)."""
    pass
