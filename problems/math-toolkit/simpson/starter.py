import math


def trapezoid(coeffs: list, a: float, b: float, n: int) -> float:
    """Trapezoid-rule estimate of the integral over [a, b] of the polynomial (coefficients highest degree
    first), using n equal panels."""
    pass


def simpson(coeffs: list, a: float, b: float, n: int) -> float:
    """Simpson's-rule estimate with n equal panels; None if n is odd or n < 2."""
    pass


def normal_prob(a: float, b: float, n: int) -> float:
    """Follow-up: Simpson's-rule estimate (n panels) of P(a <= Z <= b) for a standard normal Z."""
    pass
