def min_variance_weights(cov: list) -> list:
    """Weights summing to 1 (shorting allowed) with the least variance w' cov w; None if cov is not positive definite."""
    pass


def efficient_weights(cov: list, mu: list, target: float) -> list:
    """Follow-up: least variance subject to weights summing to 1 and expected return mu' w = target; None if undefined."""
    pass


def tangency_weights(cov: list, mu: list) -> list:
    """Follow-up: cov^-1 mu scaled so that the weights sum to 1; None if that sum is zero or cov is not positive definite."""
    pass
