def iqi_step(a: float, fa: float, b: float, fb: float, c: float, fc: float) -> float:
    """Where the quadratic x(y) through (fa, a), (fb, b), (fc, c) crosses y = 0. None if two f values are equal."""
    pass


def brent_root(coeffs: list, lo: float, hi: float, tol: float) -> float:
    """A root of the polynomial (highest degree first) in [lo, hi], within tol. None if f(lo), f(hi) share a sign."""
    pass


def irr(cashflows: list) -> float:
    """Follow-up: the internal rate of return r > -1 of cash flows at t = 0, 1, 2, ... None if no sign change."""
    pass
