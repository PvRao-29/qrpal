"""Tests for the matching engine.

Every expected value is pinned. The small cases are written out by hand, step by step, and checked against
Model below; the random streams take their answers from Model. Model is the plainest possible book: a dict from
price to a Python list of [id, qty] in arrival order, and the best price found with max() / min() over the keys
on every call. It shares nothing with the price-indexed arrays and linked queues of solution.cpp, so validation
checks the C++ reference against an independent implementation instead of against itself.
"""
import random

from engine.spec import cls

CLASS = "MatchingEngine"


class Model:
    def __init__(self, min_price, max_price, max_orders):
        self.book = {"B": {}, "S": {}}      # side -> price -> [[id, qty], ...], oldest first
        self.where = {}                     # resting id -> (side, price)

    def _best(self, side):
        prices = self.book[side].keys()
        if not prices:
            return None
        return max(prices) if side == "B" else min(prices)

    def _crossing(self, side, price):
        """Opposite-side levels an order (side, price) can trade with, best first."""
        other = "S" if side == "B" else "B"
        ok = [p for p in self.book[other] if (p <= price if side == "B" else p >= price)]
        return other, sorted(ok, reverse=(other == "B"))

    def _match(self, side, price, qty):
        fills = []
        other, prices = self._crossing(side, price)
        for p in prices:
            queue = self.book[other][p]
            while queue and qty > 0:
                rid, rqty = queue[0]
                q = min(qty, rqty)
                fills.append([rid, p, q])
                qty -= q
                if q == rqty:
                    queue.pop(0)
                    del self.where[rid]
                else:
                    queue[0][1] -= q
            if not queue:
                del self.book[other][p]
            if qty == 0:
                break
        return fills, qty

    def _remove(self, oid):
        side, price = self.where.pop(oid)
        queue = self.book[side][price]
        k = next(i for i, (rid, _) in enumerate(queue) if rid == oid)
        entry = queue.pop(k)
        if not queue:
            del self.book[side][price]
        return side, price, entry[1]

    def limit(self, oid, side, price, qty):
        fills, left = self._match(side, price, qty)
        if left > 0:
            self.book[side].setdefault(price, []).append([oid, left])
            self.where[oid] = (side, price)
        return fills

    def ioc(self, oid, side, price, qty):
        return self._match(side, price, qty)[0]

    def fok(self, oid, side, price, qty):
        other, prices = self._crossing(side, price)
        available = sum(q for p in prices for _, q in self.book[other][p])
        return self._match(side, price, qty)[0] if available >= qty else []

    def cancel(self, oid):
        if oid not in self.where:
            return False
        self._remove(oid)
        return True

    def modify(self, oid, new_price, new_qty):
        if oid not in self.where:
            return None
        side, price = self.where[oid]
        entry = next(e for e in self.book[side][price] if e[0] == oid)
        if new_price == price and new_qty <= entry[1]:
            entry[1] = new_qty
            return []
        self._remove(oid)
        return self.limit(oid, side, new_price, new_qty)

    def _top(self, side):
        p = self._best(side)
        return None if p is None else [p, sum(q for _, q in self.book[side][p])]

    def best_bid(self):
        return self._top("B")

    def best_ask(self):
        return self._top("S")

    def order_qty(self, oid):
        if oid not in self.where:
            return None
        side, price = self.where[oid]
        return next(q for rid, q in self.book[side][price] if rid == oid)


def model(init, ops):
    m = Model(*init)
    return [getattr(m, method)(*args) for method, args in ops]


def script(name, init, steps, **kw):
    """A test written out by hand: steps are (method, args, expected result)."""
    ops = [[m, a] for m, a, _ in steps]
    expected = [e for _, _, e in steps]
    assert model(init, ops) == expected, f"{name}: the hand-written answers and the model disagree"
    return cls(name, CLASS, init, ops, expected=expected, **kw)


def stream(name, seed, n, lo, hi, price, max_qty, follow_up=False, p_modify=0.1, **kw):
    """n random calls on MatchingEngine(lo, hi, n). `price(rng, side)` draws a limit price. Cancels and modifies
    mostly target orders that are resting (a live Model tracks which), sometimes ids that are not."""
    rng = random.Random(seed)
    m, ops, out, next_id = Model(lo, hi, n), [], [], 1

    def call(method, *args):
        ops.append([method, list(args)])
        out.append(getattr(m, method)(*args))

    def some_id():
        if m.where and rng.random() < 0.85:
            return rng.choice(sorted(m.where))
        return rng.randint(1, next_id + 3)          # filled, cancelled, or never seen

    base = 0.12 + p_modify if follow_up else 0.1      # the cancel and query bands start here
    for _ in range(n):
        r = rng.random()
        side = rng.choice("BS")
        if follow_up and r < 0.12:
            call(rng.choice(["ioc", "fok"]), next_id, side, price(rng, side), rng.randint(1, 3 * max_qty))
            next_id += 1
        elif follow_up and r < 0.12 + p_modify:
            oid = some_id()
            if oid in m.where:
                s, p = m.where[oid]
                q = m.order_qty(oid)
                kind = rng.random()
                if kind < 0.4:
                    call("modify", oid, p, rng.randint(1, q))                    # reduce or keep: stays in place
                elif kind < 0.6:
                    call("modify", oid, p, q + rng.randint(1, max_qty))          # more quantity: to the back
                else:
                    call("modify", oid, price(rng, s), rng.randint(1, max_qty))  # new price: may trade
            else:
                call("modify", oid, price(rng, side), rng.randint(1, max_qty))
        elif r < base + 0.15:
            call("cancel", some_id())
        elif r < base + 0.3:
            query = rng.choice(["best_bid", "best_ask", "order_qty"])
            call(query, *([some_id()] if query == "order_qty" else []))
        else:
            call("limit", next_id, side, price(rng, side), rng.randint(1, max_qty))
            next_id += 1
    assert model([lo, hi, n], ops) == out, f"{name}: a fresh model disagrees with the live one"
    return cls(name, CLASS, [lo, hi, n], ops, expected=out, **kw)


def near(center, spread):
    return lambda rng, side: center + rng.randint(-spread, spread)


def anywhere(lo, hi):
    return lambda rng, side: rng.randint(lo, hi)


FU = {"tag": "Follow-up"}


def tests():
    return [
        script("The example from the statement", [90, 110, 100], [
            ("limit", [1, "S", 101, 5], []),
            ("limit", [2, "S", 101, 3], []),
            ("limit", [3, "S", 103, 4], []),
            ("limit", [4, "B", 99, 6], []),
            ("best_ask", [], [101, 8]),
            ("best_bid", [], [99, 6]),
            ("limit", [5, "B", 102, 7], [[1, 101, 5], [2, 101, 2]]),
            ("order_qty", [2], 1),
            ("best_ask", [], [101, 1]),
            ("cancel", [2], True),
            ("best_ask", [], [103, 4]),
            ("order_qty", [5], None),
            ("cancel", [5], False)]),
        script("Empty book", [0, 10, 10], [
            ("best_bid", [], None), ("best_ask", [], None), ("order_qty", [1], None), ("cancel", [1], False),
            ("limit", [1, "B", 5, 3], []), ("best_bid", [], [5, 3]), ("best_ask", [], None),
            ("cancel", [1], True), ("best_bid", [], None), ("cancel", [1], False)]),
        script("Fills happen at the resting price", [90, 120, 10], [
            ("limit", [1, "S", 101, 2], []),
            ("limit", [2, "S", 102, 3], []),
            ("limit", [3, "B", 110, 4], [[1, 101, 2], [2, 102, 2]]),
            ("best_ask", [], [102, 1]),
            ("best_bid", [], None),
            ("limit", [4, "B", 100, 5], []),
            ("limit", [5, "S", 91, 6], [[4, 100, 5]]),
            ("best_ask", [], [91, 1]),
            ("best_bid", [], None)]),
        script("A sweep through three levels rests the remainder", [1, 1000, 50], [
            ("limit", [1, "S", 500, 2], []), ("limit", [2, "S", 501, 3], []),
            ("limit", [3, "S", 503, 4], []), ("limit", [4, "S", 504, 1], []),
            ("limit", [5, "B", 503, 12], [[1, 500, 2], [2, 501, 3], [3, 503, 4]]),
            ("best_bid", [], [503, 3]), ("best_ask", [], [504, 1]),
            ("order_qty", [5], 3), ("order_qty", [3], None)]),
        script("First in, first out within a price", [90, 110, 10], [
            ("limit", [1, "B", 100, 5], []), ("limit", [2, "B", 100, 5], []), ("limit", [3, "B", 100, 5], []),
            ("best_bid", [], [100, 15]),
            ("limit", [4, "S", 100, 7], [[1, 100, 5], [2, 100, 2]]),
            ("order_qty", [2], 3),
            ("limit", [5, "B", 100, 1], []),
            ("limit", [6, "S", 99, 9], [[2, 100, 3], [3, 100, 5], [5, 100, 1]]),
            ("best_bid", [], None), ("best_ask", [], None)]),
        script("Cancel from the middle of a queue", [90, 110, 10], [
            ("limit", [1, "S", 105, 1], []), ("limit", [2, "S", 105, 2], []),
            ("limit", [3, "S", 105, 3], []), ("limit", [4, "S", 105, 4], []),
            ("cancel", [2], True), ("cancel", [2], False),
            ("best_ask", [], [105, 8]), ("order_qty", [2], None),
            ("limit", [5, "B", 105, 5], [[1, 105, 1], [3, 105, 3], [4, 105, 1]]),
            ("order_qty", [4], 3), ("cancel", [4], True), ("best_ask", [], None), ("cancel", [3], False)]),
        script("The best price moves when its level empties", [0, 100000, 10], [
            ("limit", [1, "B", 50000, 1], []), ("limit", [2, "B", 3, 2], []),
            ("limit", [3, "B", 49999, 1], []), ("limit", [4, "S", 99990, 5], []),
            ("best_bid", [], [50000, 1]),
            ("cancel", [1], True), ("best_bid", [], [49999, 1]),
            ("limit", [5, "S", 49999, 1], [[3, 49999, 1]]),
            ("best_bid", [], [3, 2]),
            ("cancel", [2], True), ("best_bid", [], None),
            ("limit", [6, "B", 99990, 2], [[4, 99990, 2]]),
            ("best_ask", [], [99990, 3]),
            ("cancel", [4], True), ("best_ask", [], None)]),
        script("Both edges of the band, negative prices included", [-50, 50, 10], [
            ("limit", [1, "S", 50, 3], []), ("limit", [2, "B", -50, 4], []),
            ("best_bid", [], [-50, 4]), ("best_ask", [], [50, 3]),
            ("limit", [3, "B", 50, 5], [[1, 50, 3]]),
            ("best_bid", [], [50, 2]), ("best_ask", [], None),
            ("limit", [4, "S", -50, 10], [[3, 50, 2], [2, -50, 4]]),
            ("best_ask", [], [-50, 4]), ("best_bid", [], None)]),
        stream("Random stream near the touch", 11, 3000, 900, 1100, near(1000, 5), 20, hidden=True),
        stream("Random stream over a wide band", 12, 2000, 0, 200000, anywhere(0, 200000), 50, hidden=True),
        stream("Random stream on a one-tick band, unit sizes", 13, 2000, 7, 7, near(7, 0), 1, hidden=True),

        script("Follow-up: the example from the statement", [90, 110, 100], [
            ("limit", [1, "S", 101, 5], []), ("limit", [2, "S", 101, 3], []), ("limit", [3, "S", 103, 4], []),
            ("limit", [4, "B", 99, 6], []), ("limit", [5, "B", 102, 7], [[1, 101, 5], [2, 101, 2]]),
            ("cancel", [2], True),
            ("modify", [4, 99, 2], []),
            ("ioc", [6, "S", 99, 5], [[4, 99, 2]]),
            ("best_bid", [], None),
            ("fok", [7, "B", 103, 5], []),
            ("fok", [8, "B", 103, 4], [[3, 103, 4]]),
            ("modify", [3, 103, 1], None),
            ("best_ask", [], None)], **FU),
        script("Follow-up: IOC drops what it cannot fill", [90, 110, 10], [
            ("limit", [1, "S", 101, 3], []), ("limit", [2, "S", 102, 3], []),
            ("ioc", [3, "B", 101, 5], [[1, 101, 3]]),
            ("best_bid", [], None), ("best_ask", [], [102, 3]), ("order_qty", [3], None),
            ("ioc", [4, "S", 95, 2], []), ("best_ask", [], [102, 3]),
            ("ioc", [5, "B", 110, 10], [[2, 102, 3]]), ("best_ask", [], None), ("best_bid", [], None)], **FU),
        script("Follow-up: FOK is all or nothing", [90, 110, 10], [
            ("limit", [1, "S", 101, 2], []), ("limit", [2, "S", 101, 2], []), ("limit", [3, "S", 103, 3], []),
            ("fok", [4, "B", 102, 5], []),
            ("fok", [5, "B", 103, 8], []),
            ("best_ask", [], [101, 4]), ("order_qty", [1], 2), ("order_qty", [4], None),
            ("fok", [6, "B", 103, 7], [[1, 101, 2], [2, 101, 2], [3, 103, 3]]),
            ("best_ask", [], None),
            ("fok", [7, "S", 100, 1], []), ("best_bid", [], None)], **FU),
        script("Follow-up: a smaller modify keeps its place", [90, 110, 10], [
            ("limit", [1, "B", 100, 5], []), ("limit", [2, "B", 100, 5], []),
            ("modify", [1, 100, 2], []), ("order_qty", [1], 2), ("best_bid", [], [100, 7]),
            ("limit", [3, "S", 100, 3], [[1, 100, 2], [2, 100, 1]]),
            ("limit", [4, "B", 100, 1], []),
            ("modify", [2, 100, 4], []),
            ("limit", [5, "S", 100, 5], [[2, 100, 4], [4, 100, 1]]),
            ("best_bid", [], None)], **FU),
        script("Follow-up: more quantity or a new price goes to the back", [90, 110, 10], [
            ("limit", [1, "B", 100, 2], []), ("limit", [2, "B", 100, 2], []),
            ("modify", [1, 100, 3], []),
            ("limit", [3, "S", 100, 2], [[2, 100, 2]]),
            ("order_qty", [1], 3),
            ("limit", [4, "B", 100, 1], []),
            ("modify", [1, 101, 3], []), ("best_bid", [], [101, 3]),
            ("modify", [1, 100, 3], []), ("best_bid", [], [100, 4]),
            ("limit", [5, "S", 100, 2], [[4, 100, 1], [1, 100, 1]]),
            ("order_qty", [1], 2)], **FU),
        script("Follow-up: a modify that crosses the book trades", [90, 110, 10], [
            ("limit", [1, "S", 105, 4], []), ("limit", [2, "B", 100, 6], []),
            ("modify", [2, 106, 6], [[1, 105, 4]]),
            ("best_bid", [], [106, 2]), ("best_ask", [], None), ("order_qty", [2], 2),
            ("modify", [9, 100, 1], None), ("modify", [1, 105, 1], None),
            ("modify", [2, 106, 1], []), ("best_bid", [], [106, 1])], **FU),
        stream("Follow-up: random stream with every order type near the touch", 21, 3000, 900, 1100,
               near(1000, 5), 20, follow_up=True, hidden=True, **FU),
        stream("Follow-up: random stream with every order type over a wide band", 22, 2000, -100000, 100000,
               anywhere(-100000, 100000), 50, follow_up=True, hidden=True, **FU),
        stream("Follow-up: heavy modify traffic at a few prices", 23, 3000, 1, 1000, near(500, 2), 10,
               follow_up=True, p_modify=0.35, hidden=True, **FU),
    ]


def scale(n):
    """n/2 orders rest on four deep levels (two each side, five ticks from the touch), so every queue holds about
    n/8 orders. Then n rounds of: a sell joins the queue at the touch and a buy trades with it, two random deep
    orders are cancelled and replaced, and both best prices are read. The band, [0, 2n], grows with n too.
    A solution that searches a queue (or the whole book) to cancel, or scans the band to find the best price,
    pays O(n) per operation here; the reference pays O(1)."""
    rng = random.Random(n)
    mid, ops, deep, nid = n, [], [], 0

    def rest_deep():
        nonlocal nid
        nid += 1
        side = rng.choice("BS")
        price = mid - rng.randint(5, 6) if side == "B" else mid + rng.randint(5, 6)
        ops.append(["limit", [nid, side, price, rng.randint(1, 9)]])
        deep.append(nid)

    def cancel_deep():
        k = rng.randrange(len(deep))
        deep[k], deep[-1] = deep[-1], deep[k]
        ops.append(["cancel", [deep.pop()]])

    for _ in range(n // 2):
        rest_deep()
    for _ in range(n):
        q = rng.randint(1, 5)
        nid += 1
        ops.append(["limit", [nid, "S", mid, q]])
        nid += 1
        ops.append(["limit", [nid, "B", mid, q]])
        for _ in range(2):
            cancel_deep()
            rest_deep()
        ops.append(["best_bid", []])
        ops.append(["best_ask", []])
    return cls(f"n={n}", CLASS, [0, 2 * n, n], ops)


SCALE = {"sizes": [2000, 4000, 8000, 16000, 32000, 64000, 128000],
         "label": "n = resting orders (n/2 deep, then n rounds of trade, cancel, replace, read)",
         "per_op": True, "max_single": 0.25}
