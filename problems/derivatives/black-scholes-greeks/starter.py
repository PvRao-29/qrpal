def bs_price(S: float, K: float, T: float, r: float, q: float, sigma: float, kind: str) -> float:
    """Black-Scholes price of a European "call" or "put"."""
    pass


def bs_greeks(S: float, K: float, T: float, r: float, q: float, sigma: float, kind: str) -> dict:
    """{"delta", "gamma", "vega", "theta", "rho"} with the conventions in the statement."""
    pass


def bs_second_order(S: float, K: float, T: float, r: float, q: float, sigma: float) -> dict:
    """Follow-up: {"vanna", "volga"}."""
    pass
