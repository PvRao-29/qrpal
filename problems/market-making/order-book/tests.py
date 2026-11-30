import random
from engine.spec import cls


def case(name, steps, **kw):
    """steps: (method, args, expected return value)."""
    return cls(name, "OrderBook", [], [[m, a] for m, a, _ in steps], expected=[e for _, _, e in steps], **kw)


def _stream(seed, n, lo, hi, max_qty, p_cancel=0.2, p_query=0.15):
    """A random stream of adds (prices in [lo, hi]), cancels of earlier ids, and top-of-book queries."""
    rng = random.Random(seed)
    ops, next_id = [], 1
    for _ in range(n):
        r = rng.random()
        if r < p_cancel and next_id > 1:
            ops.append(["cancel", [rng.randint(1, next_id - 1)]])
        elif r < p_cancel + p_query:
            ops.append([rng.choice(["best_bid", "best_ask"]), []])
        else:
            ops.append(["add", [next_id, rng.choice("BS"), rng.randint(lo, hi), rng.randint(1, max_qty)]])
            next_id += 1
    return ops


def tests():
    return [
        case("The example from the statement", [
            ("add", [1, "S", 101, 5], []),
            ("add", [2, "S", 101, 4], []),
            ("add", [3, "S", 103, 9], []),
            ("add", [4, "B", 99, 10], []),
            ("best_bid", [], [99, 10]),
            ("best_ask", [], [101, 9]),
            ("add", [5, "B", 102, 12], [[1, 101, 5], [2, 101, 4]]),
            ("best_bid", [], [102, 3]),
            ("best_ask", [], [103, 9]),
            ("cancel", [2], False),
            ("cancel", [5], True),
            ("best_bid", [], [99, 10]),
            ("add", [6, "S", 99, 4], [[4, 99, 4]]),
            ("best_bid", [], [99, 6]),
        ]),
        case("Empty book", [
            ("best_bid", [], None),
            ("best_ask", [], None),
            ("cancel", [1], False),
        ]),
        case("An exact cross empties both sides", [
            ("add", [1, "S", 50, 7], []),
            ("add", [2, "B", 50, 7], [[1, 50, 7]]),
            ("best_bid", [], None),
            ("best_ask", [], None),
            ("cancel", [1], False),
            ("cancel", [2], False),
        ]),
        case("Sweep two levels, rest the remainder", [
            ("add", [1, "S", 101, 5], []),
            ("add", [2, "S", 102, 5], []),
            ("add", [3, "S", 104, 5], []),
            ("add", [4, "B", 103, 20], [[1, 101, 5], [2, 102, 5]]),
            ("best_bid", [], [103, 10]),
            ("best_ask", [], [104, 5]),
        ]),
        case("Time priority at one price", [
            ("add", [1, "B", 100, 5], []),
            ("add", [2, "B", 100, 5], []),
            ("add", [3, "B", 100, 5], []),
            ("best_bid", [], [100, 15]),
            ("add", [4, "S", 100, 7], [[1, 100, 5], [2, 100, 2]]),
            ("best_bid", [], [100, 8]),
            ("add", [5, "S", 100, 3], [[2, 100, 3]]),
            ("best_bid", [], [100, 5]),
        ]),
        case("Price beats time", [
            ("add", [1, "B", 99, 5], []),
            ("add", [2, "B", 100, 5], []),
            ("add", [3, "S", 98, 6], [[2, 100, 5], [1, 99, 1]]),
            ("best_bid", [], [99, 4]),
            ("best_ask", [], None),
        ]),
        case("A sell sweeps the bids and rests", [
            ("add", [1, "B", 100, 3], []),
            ("add", [2, "B", 99, 3], []),
            ("add", [3, "B", 98, 3], []),
            ("add", [4, "S", 99, 10], [[1, 100, 3], [2, 99, 3]]),
            ("best_ask", [], [99, 4]),
            ("best_bid", [], [98, 3]),
        ]),
        case("Cancel, then match", [
            ("add", [1, "S", 101, 5], []),
            ("add", [2, "S", 101, 5], []),
            ("cancel", [1], True),
            ("best_ask", [], [101, 5]),
            ("add", [3, "B", 101, 5], [[2, 101, 5]]),
            ("cancel", [1], False),
            ("cancel", [2], False),
            ("cancel", [3], False),
            ("cancel", [42], False),
        ]),
        case("Cancel what is left of a partly filled order", [
            ("add", [1, "B", 100, 10], []),
            ("add", [2, "S", 100, 4], [[1, 100, 4]]),
            ("cancel", [1], True),
            ("best_bid", [], None),
            ("add", [3, "S", 100, 4], []),
            ("best_ask", [], [100, 4]),
        ]),
        case("A remainder queues behind nothing, then ahead of later orders", [
            ("add", [1, "B", 100, 5], []),
            ("add", [2, "S", 100, 8], [[1, 100, 5]]),
            ("add", [3, "S", 100, 2], []),
            ("best_ask", [], [100, 5]),
            ("add", [4, "B", 100, 4], [[2, 100, 3], [3, 100, 1]]),
            ("best_ask", [], [100, 1]),
        ]),
        cls("Random stream: tight price band", "OrderBook", [], _stream(1, 300, 98, 102, 20), hidden=True),
        cls("Random stream: single price, unit sizes", "OrderBook", [], _stream(2, 300, 100, 100, 1, p_cancel=0.3), hidden=True),
        cls("Random stream: wide band, deep book", "OrderBook", [], _stream(3, 400, 80, 120, 50, p_cancel=0.3), hidden=True),
        cls("Random stream: big orders through thin levels", "OrderBook", [], _stream(4, 400, 95, 105, 200, p_cancel=0.1), hidden=True),
        cls("Random stream: mostly cancels and queries", "OrderBook", [], _stream(5, 400, 97, 103, 10, p_cancel=0.4, p_query=0.3), hidden=True),
        cls("Random stream: 3000 operations", "OrderBook", [], _stream(6, 3000, 90, 110, 30, p_cancel=0.25, p_query=0.1), hidden=True),
    ]


def _bench_ops(n):
    """Build a deep uncrossed book with n/2 orders, then cancel, query and send marketable orders."""
    rng = random.Random(n)
    ops = []
    build = n // 2
    for i in range(1, build + 1):
        if i % 2:
            ops.append(["add", [i, "B", rng.randint(1, 10000), rng.randint(1, 10)]])
        else:
            ops.append(["add", [i, "S", rng.randint(10001, 20000), rng.randint(1, 10)]])
    next_id = build + 1
    for _ in range(n - build):
        r = rng.random()
        if r < 0.4:
            ops.append(["cancel", [rng.randint(1, next_id - 1)]])
        elif r < 0.6:
            ops.append([rng.choice(["best_bid", "best_ask"]), []])
        else:
            side = rng.choice("BS")
            ops.append(["add", [next_id, side, 20000 if side == "B" else 1, rng.randint(1, 10)]])
            next_id += 1
    return ops


def scale(n):
    return cls(f"n={n}", "OrderBook", [], _bench_ops(n))


SCALE = {"sizes": [1000, 2000, 4000, 8000, 16000, 32000], "label": "n = number of operations", "per_op": True}
