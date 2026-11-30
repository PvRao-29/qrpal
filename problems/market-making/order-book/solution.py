"""Limit order book with price-time priority.

Each side is a heap of (price key, arrival sequence, order id): bids keyed by -price, asks by +price, so the
top of each heap is the order with the best price and, within that price, the earliest arrival. `live` maps
order id -> [side, price, remaining]; an id that is not in `live` is dead, and dead heap entries are skipped
when they reach the top (lazy deletion), so cancel is O(1). `depth` keeps the total resting quantity per price
so best_bid / best_ask can report the size without scanning.

add:     pop/fill from the opposite heap while the top price crosses the limit; rest any remainder.
cancel:  drop the id from `live` and reduce the depth at its price.

Each order is pushed once and popped at most once: O(log n) amortised per operation, O(n) space.
"""
import heapq


class OrderBook:
    def __init__(self):
        self._heap = {"B": [], "S": []}
        self._depth = {"B": {}, "S": {}}
        self._live = {}
        self._seq = 0

    def _top(self, side):
        """The best live order on a side as [side, price, remaining] (and its id), or (None, None)."""
        heap = self._heap[side]
        while heap:
            oid = heap[0][2]
            order = self._live.get(oid)
            if order is not None:
                return oid, order
            heapq.heappop(heap)                 # filled or cancelled earlier
        return None, None

    def _reduce(self, side, price, qty):
        level = self._depth[side]
        level[price] -= qty
        if level[price] == 0:
            del level[price]

    def add(self, order_id, side, price, qty):
        other = "S" if side == "B" else "B"
        fills = []
        while qty > 0:
            oid, order = self._top(other)
            if order is None:
                break
            rest_price = order[1]
            if (rest_price > price) if side == "B" else (rest_price < price):
                break                           # best opposite price no longer crosses
            traded = min(qty, order[2])
            fills.append([oid, rest_price, traded])
            qty -= traded
            order[2] -= traded
            self._reduce(other, rest_price, traded)
            if order[2] == 0:
                del self._live[oid]
        if qty > 0:
            self._seq += 1
            self._live[order_id] = [side, price, qty]
            heapq.heappush(self._heap[side], (-price if side == "B" else price, self._seq, order_id))
            self._depth[side][price] = self._depth[side].get(price, 0) + qty
        return fills

    def cancel(self, order_id):
        order = self._live.pop(order_id, None)
        if order is None:
            return False
        self._reduce(order[0], order[1], order[2])
        return True

    def _best(self, side):
        _, order = self._top(side)
        if order is None:
            return None
        return [order[1], self._depth[side][order[1]]]

    def best_bid(self):
        return self._best("B")

    def best_ask(self):
        return self._best("S")
