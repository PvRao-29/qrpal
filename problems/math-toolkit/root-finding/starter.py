def newton_steps(coeffs: list, x0: float, steps: int) -> float:
    """x after exactly `steps` Newton steps from x0 on the polynomial with these coefficients
    (highest degree first). None if a step would start where the derivative is exactly 0."""
    pass


def bisect(coeffs: list, lo: float, hi: float, tol: float) -> float:
    """Bisect [lo, hi] until it is no wider than tol and return the midpoint.
    None if f(lo) and f(hi) have the same sign."""
    pass


def newton_sqrt(a: float, steps: int) -> float:
    """Follow-up: Newton's iterate for sqrt(a) after exactly `steps` steps, starting from x0 = a."""
    pass
