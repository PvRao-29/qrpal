def simple_returns(prices: list) -> list:
    """out[t] = P_t / P_{t-1} - 1 for t >= 1, out[0] = None; same length as prices."""
    pass


def log_returns(prices: list) -> list:
    """out[t] = ln(P_t / P_{t-1}) for t >= 1, out[0] = None; same length as prices."""
    pass


def lagged(xs: list, k: int) -> list:
    """out[t] = xs[t - k] for t >= k, None before; same length as xs (k >= 0)."""
    pass


def forward_returns(prices: list, h: int) -> list:
    """Follow-up: out[t] = P_{t+h} / P_t - 1 while t + h is in range, None for the last h entries."""
    pass
