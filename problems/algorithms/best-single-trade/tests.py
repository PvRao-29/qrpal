import random
from engine.spec import fn

T = {"rtol": 1e-9}
F1 = {"tag": "Follow-up 1"}
F2 = {"tag": "Follow-up 2", **T}


def _walk(rng, n, start=100.0, step=0.05):
    """A random walk of prices with two decimals."""
    out, p = [], start
    for _ in range(n):
        p = max(1.0, p + rng.gauss(0, step))
        out.append(round(p, 2))
    return out


def _tick_walk(rng, n, start=5000, step=3):
    """Integer prices (in ticks), so that equal profits are exactly equal."""
    out, p = [], start
    for _ in range(n):
        p = max(1, p + rng.randint(-step, step))
        out.append(p)
    return out


def tests():
    rng = random.Random(202)
    heavy = []    # the large timing tests go last, so a slow solution still gets a verdict on the rest
    t = [
        fn("Statement example", "best_trade", [100.0, 98.5, 101.0, 99.0, 103.5, 102.0], expected=5.0, **T),
        fn("The day's low comes after the day's high", "best_trade", [10.0, 12.0, 4.0, 5.5], expected=2.0, **T),
        fn("Prices only fall", "best_trade", [5.0, 4.0, 3.0], expected=0.0, **T),
        fn("No prices", "best_trade", [], expected=0.0, **T),
        fn("One price", "best_trade", [42.0], expected=0.0, **T),
    ]
    for i, n in enumerate([60, 3000]):
        t.append(fn(f"Random walk #{i + 1}", "best_trade", _walk(rng, n), hidden=True, **T))
    heavy.append(fn("A long day of ticks (needs one pass)", "best_trade", _walk(rng, 200000, step=0.02), hidden=True, **T))

    t += [
        fn("Follow-up 1: statement example", "best_trade_days", [100, 98, 101, 99, 103, 102], expected=[1, 4], **F1),
        fn("Follow-up 1: nothing makes money", "best_trade_days", [9, 7, 7, 3], expected=None, **F1),
        fn("Follow-up 1: equal profits, take the earliest sell", "best_trade_days", [1, 3, 1, 3], expected=[0, 1], **F1),
        fn("Follow-up 1: equal profits, same sell, take the earliest buy", "best_trade_days", [2, 2, 5],
           expected=[0, 2], **F1),
        fn("Follow-up 1: two separate rallies of the same size", "best_trade_days", [3, 5, 1, 3], expected=[0, 1], **F1),
    ]
    for i, (n, lo, hi) in enumerate([(40, 1, 6), (3000, 1, 40)]):
        prices = [rng.randint(lo, hi) for _ in range(n)]
        t.append(fn(f"Follow-up 1: random ticks with many ties #{i + 1}", "best_trade_days", prices, hidden=True, **F1))
    heavy.append(fn("Follow-up 1: a long day (needs one pass)", "best_trade_days", _tick_walk(rng, 100000), hidden=True, **F1))

    t += [
        fn("Follow-up 2: statement example", "best_two_trades", [1.0, 4.0, 2.0, 7.0], expected=8.0, **F2),
        fn("Follow-up 2: one rally, so one trade is enough", "best_two_trades", [1.0, 2.0, 3.0, 4.0], expected=3.0, **F2),
        fn("Follow-up 2: three rallies, keep the best two", "best_two_trades", [1.0, 5.0, 2.0, 3.0, 1.0, 6.0],
           expected=9.0, **F2),
        fn("Follow-up 2: rallies of different sizes", "best_two_trades",
           [3.0, 3.0, 5.0, 0.0, 0.0, 3.0, 1.0, 4.0], expected=6.0, **F2),
    ]
    for i, n in enumerate([50, 4000]):
        t.append(fn(f"Follow-up 2: random walk #{i + 1}", "best_two_trades", _walk(rng, n), hidden=True, **F2))
    heavy.append(fn("Follow-up 2: a long day (needs one pass)", "best_two_trades", _walk(rng, 100000, step=0.02),
                hidden=True, **F2))
    return t + heavy


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "best_trade", _walk(rng, n))


# max_single: the profiler stops growing n once a single run takes this many seconds, so a solution in a worse
# complexity class is cut off after a few sizes instead of running into the time limit.
SCALE = {"sizes": [1000, 2000, 4000, 8000, 16000, 32000, 64000], "label": "n = len(prices)",
         "per_op": False, "max_single": 0.25}
