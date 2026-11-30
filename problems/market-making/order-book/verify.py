"""Independent oracle for the order book: a deliberately naive model. All resting orders live in one flat list of
[id, side, price, qty, arrival]; every match scans the whole list for the best counterparty (best price, then the
earliest arrival), and best_bid / best_ask sum over the list. No heaps, no per-price queues, no index by id."""


class OrderBook:
    def __init__(self):
        self.rest, self.clock = [], 0

    def add(self, order_id, side, price, qty):
        fills = []
        while qty > 0:
            if side == "B":
                cands = [o for o in self.rest if o[1] == "S" and o[2] <= price]
                key = lambda o: (o[2], o[4])
            else:
                cands = [o for o in self.rest if o[1] == "B" and o[2] >= price]
                key = lambda o: (-o[2], o[4])
            if not cands:
                break
            best = min(cands, key=key)
            q = min(qty, best[3])
            fills.append([best[0], best[2], q])
            best[3] -= q
            qty -= q
            if best[3] == 0:
                self.rest.remove(best)
        if qty > 0:
            self.clock += 1
            self.rest.append([order_id, side, price, qty, self.clock])
        return fills

    def cancel(self, order_id):
        for o in self.rest:
            if o[0] == order_id:
                self.rest.remove(o)
                return True
        return False

    def _best(self, side, pick):
        prices = [o[2] for o in self.rest if o[1] == side]
        if not prices:
            return None
        p = pick(prices)
        return [p, sum(o[3] for o in self.rest if o[1] == side and o[2] == p)]

    def best_bid(self):
        return self._best("B", max)

    def best_ask(self):
        return self._best("S", min)


def covers(t):
    return len(t.get("ops", [])) <= 6000
