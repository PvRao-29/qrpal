def gd(X: list, y: list, lr: float, steps: int) -> list:
    """Coefficients after exactly `steps` gradient-descent steps on ||y - X b||^2 / (2n), starting from b = 0."""
    pass


def max_stable_lr(X: list):
    """Follow-up: the supremum of learning rates for which gradient descent converges from every start
    (None if X is all zeros)."""
    pass


def contraction_factor(X: list, lr: float) -> float:
    """Follow-up: the worst-case factor by which one step multiplies the distance to the minimiser."""
    pass
