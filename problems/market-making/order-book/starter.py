class OrderBook:
    """A limit order book for one instrument, matched by price-time priority."""

    def __init__(self):
        pass

    def add(self, order_id: int, side: str, price: int, qty: int) -> list:
        """Match the order against the opposite side, rest any remainder. Returns fills [resting_order_id, price, qty]."""
        pass

    def cancel(self, order_id: int) -> bool:
        """Remove a resting order. False if the id is unknown, already filled or already cancelled."""
        pass

    def best_bid(self) -> list:
        """[price, total_qty] at the highest resting buy price, or None."""
        pass

    def best_ask(self) -> list:
        """[price, total_qty] at the lowest resting sell price, or None."""
        pass
