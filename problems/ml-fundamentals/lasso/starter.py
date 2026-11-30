def soft_threshold(z: float, lam: float) -> float:
    """The b minimising 0.5 * (b - z)^2 + lam * |b|."""
    pass


def lasso_1d(x: list, y: list, lam: float) -> float:
    """The b minimising 0.5 * sum (y_i - x_i * b)^2 + lam * |b|; 0.0 if x is all zeros."""
    pass


def lasso_cd(X: list, y: list, lam: float, sweeps: int) -> list:
    """Follow-up: coefficients after exactly `sweeps` cyclic coordinate-descent passes, starting from zeros."""
    pass
