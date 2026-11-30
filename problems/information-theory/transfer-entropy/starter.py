def transfer_entropy(x: list, y: list, k: int, l: int) -> float:
    """Plug-in transfer entropy from x to y in bits (target history k, source history l); None if no samples."""
    pass


def lead_lag(x: list, y: list, k: int) -> float:
    """transfer_entropy(x, y, k, k) - transfer_entropy(y, x, k, k); None if undefined."""
    pass


def gaussian_transfer_entropy(A: list, Q: list) -> list:
    """Follow-up: [TE X->Y, TE Y->X] in bits (one lag each) for the stationary Gaussian VAR(1) Z' = A Z + e, e ~ N(0, Q)."""
    pass
