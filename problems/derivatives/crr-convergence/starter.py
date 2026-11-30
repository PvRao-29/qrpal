def crr_price(S: float, K: float, T: float, r: float, q: float, sigma: float, n: int, kind: str):
    """European option price on an n-step CRR tree, or None if p is not in (0, 1)."""
    pass


def crr_error(S: float, K: float, T: float, r: float, q: float, sigma: float, n: int, kind: str):
    """crr_price minus the Black-Scholes price."""
    pass


def crr_smoothed(S: float, K: float, T: float, r: float, q: float, sigma: float, n: int, kind: str):
    """Follow-up: the average of the n-step and (n + 1)-step prices."""
    pass
