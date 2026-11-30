def short_slope(b1: float, b2: float, rho: float, s1: float, s2: float) -> float:
    """Population slope of y on x1 alone when the truth is y = b1*x1 + b2*x2 + noise."""
    pass


def attenuated_slope(beta: float, var_x: float, var_noise: float) -> float:
    """Follow-up: population slope of y on a noisy measurement of x (noise variance var_noise)."""
    pass


def partial_slope(X: list, y: list, j: int) -> float:
    """Follow-up 2: coefficient on column j (0-based) in the regression of y on all columns of X plus an intercept."""
    pass
