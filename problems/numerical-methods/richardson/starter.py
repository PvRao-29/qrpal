import math


def richardson(estimates: list, ratio: float, p: int, q: int) -> float:
    """Extrapolate A(h), A(h/r), A(h/r^2), ... with error c1 h^p + c2 h^(p+q) + ... using all the estimates.
    None for an empty list."""
    pass


def extrapolated_derivative(name: str, x: float, h: float, levels: int) -> float:
    """Central differences of math.<name> at x with steps h, h/2, ..., h/2^(levels-1), extrapolated."""
    pass
