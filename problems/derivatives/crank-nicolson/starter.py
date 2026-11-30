def cn_price(S0: float, K: float, T: float, r: float, q: float, sigma: float, kind: str,
             S_max: float, M: int, N: int) -> float:
    """Crank-Nicolson price of a European option on the stated grid, interpolated linearly at S0."""
    pass


def theta_scheme_price(S0: float, K: float, T: float, r: float, q: float, sigma: float, kind: str,
                       S_max: float, M: int, N: int, theta: float) -> float:
    """Follow-up: the same with a general theta (0 explicit, 1/2 Crank-Nicolson, 1 implicit)."""
    pass
