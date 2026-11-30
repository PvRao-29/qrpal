def parity_gap(S: float, K: float, T: float, r: float, q: float, call: float, put: float) -> float:
    """call - put - (S e^{-qT} - K e^{-rT})."""
    pass


def implied_forward(K: float, T: float, r: float, call: float, put: float) -> float:
    """The forward F with call - put = e^{-rT} (F - K)."""
    pass


def parity_trade(S: float, K: float, T: float, r: float, q: float,
                 call_bid: float, call_ask: float, put_bid: float, put_ask: float):
    """Part 2: [calls, puts, shares, bonds, profit] of the riskless trade, or None."""
    pass
