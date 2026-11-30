import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}


def _noisy(rng, n, lo=95.0, hi=105.0):
    return [round(rng.uniform(lo, hi), 2) for _ in range(n)]


def _rising(rng, n):
    """A steady climb with a little noise: the window's minimum is always one of its oldest ticks."""
    return [round(100 + 0.01 * i + rng.uniform(0, 0.05), 2) for i in range(n)]


def _ticks(rng, n, max_gap):
    """Strictly increasing integer timestamps with irregular gaps."""
    out, t = [], 0
    for _ in range(n):
        t += rng.randint(1, max_gap)
        out.append(t)
    return out


def tests():
    rng = random.Random(404)
    heavy = []    # the large timing tests go last, so a slow solution still gets a verdict on the rest
    t = [
        fn("Statement example", "rolling_min", [4.0, 2.0, 12.0, 11.0, 5.0, 8.0], 3, expected=[2.0, 2.0, 5.0, 5.0], **T),
        fn("Window of one", "rolling_min", [3.0, 1.0, 2.0], 1, expected=[3.0, 1.0, 2.0], **T),
        fn("Window as long as the series", "rolling_min", [3.0, 1.0, 2.0], 3, expected=[1.0], **T),
        fn("Window longer than the series", "rolling_min", [3.0, 1.0, 2.0], 4, expected=[]),
        fn("Rising prices: the minimum is always the oldest", "rolling_min", [1.0, 2.0, 3.0, 4.0, 5.0], 2,
           expected=[1.0, 2.0, 3.0, 4.0], **T),
        fn("Falling prices: the minimum is always the newest", "rolling_min", [5.0, 4.0, 3.0, 2.0, 1.0], 2,
           expected=[4.0, 3.0, 2.0, 1.0], **T),
        fn("Repeated values", "rolling_min", [3.0, 3.0, 3.0, 1.0, 3.0, 3.0, 3.0], 3,
           expected=[3.0, 1.0, 1.0, 1.0, 3.0], **T),
    ]
    t.append(fn("Random ticks, short window", "rolling_min", _noisy(rng, 300), 7, hidden=True, **T))
    t.append(fn("Random ticks, medium window", "rolling_min", _noisy(rng, 20000), 500, hidden=True, **T))
    heavy.append(fn("A long climb, window of half the series (needs O(n))", "rolling_min", _rising(rng, 300000), 150000,
                hidden=True, **T))

    t += [
        fn("Follow-up: statement example", "rolling_min_time", [0, 10, 25, 30, 70], [5.0, 3.0, 4.0, 6.0, 9.0], 20,
           expected=[5.0, 3.0, 3.0, 4.0, 9.0], **F, **T),
        fn("Follow-up: a horizon of one keeps only the tick itself", "rolling_min_time", [1, 2, 3], [9.0, 7.0, 8.0], 1,
           expected=[9.0, 7.0, 8.0], **F, **T),
        fn("Follow-up: a horizon longer than the day is the running minimum", "rolling_min_time",
           [3, 8, 20, 21, 50], [6.0, 7.0, 4.0, 5.0, 4.5], 1000, expected=[6.0, 6.0, 4.0, 4.0, 4.0], **F, **T),
        fn("Follow-up: a burst, then a quiet spell", "rolling_min_time", [100, 101, 102, 103, 500, 501],
           [2.0, 1.0, 3.0, 4.0, 9.0, 8.0], 100, expected=[2.0, 1.0, 1.0, 1.0, 9.0, 8.0], **F, **T),
        fn("Follow-up: no ticks", "rolling_min_time", [], [], 5, expected=[], **F),
    ]
    for i, (n, gap, horizon) in enumerate([(200, 9, 30), (5000, 40, 1500)]):
        t.append(fn(f"Follow-up: random ticks #{i + 1}", "rolling_min_time", _ticks(rng, n, gap), _noisy(rng, n),
                    horizon, hidden=True, **F, **T))
    n = 200000
    heavy.append(fn("Follow-up: a long climb, about 80,000 ticks per horizon (needs O(n))", "rolling_min_time",
                _ticks(rng, n, 9), _rising(rng, n), 400000, hidden=True, **F, **T))
    return t + heavy


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "rolling_min", _rising(rng, n), n // 2)


# max_single: the profiler stops growing n once a single run takes this many seconds, so a solution in a worse
# complexity class is cut off after a few sizes instead of running into the time limit.
SCALE = {"sizes": [1000, 2000, 4000, 8000, 16000, 32000, 64000], "label": "n = len(xs), window = n // 2",
         "per_op": False, "max_single": 0.25}
