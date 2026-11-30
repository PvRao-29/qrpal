def digital_prices(S: float, K: float, T: float, r: float, q: float, sigma: float) -> list:
    """[cash-or-nothing call, asset-or-nothing call] under Black-Scholes."""
    pass


def call_spread_digital(S: float, K: float, T: float, r: float, q: float, sigma: float, eps: float) -> float:
    """(C(K - eps) - C(K)) / eps with Black-Scholes calls."""
    pass


def smile_digital(S: float, K: float, T: float, r: float, q: float, sigma: float, skew: float) -> float:
    """Follow-up: the digital implied by calls priced at sigma(K') = sigma + skew (K' - K)."""
    pass
