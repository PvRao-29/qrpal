def quotes(v_low: float, v_high: float, p_high: float, informed: float) -> list:
    """[bid, ask] with bid = E[value | next order is a sell] and ask = E[value | next order is a buy]."""
    pass


def belief_after(p_high: float, informed: float, trades: str) -> float:
    """Follow-up: P(value is high) after observing the orders in `trades` ("B" = buy, "S" = sell)."""
    pass
