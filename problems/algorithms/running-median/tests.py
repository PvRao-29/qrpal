import bisect
import random
from engine.spec import cls

T = {"rtol": 1e-9}


def _replay(values, every=1):
    """add each value and ask for the median after every `every`-th one.
    Expected medians come from a sorted list kept with bisect (independent of the two-heap reference)."""
    ops, expected, data = [], [], []
    for i, v in enumerate(values):
        ops.append(["add", [v]])
        expected.append(None)
        bisect.insort(data, v)
        if (i + 1) % every == 0:
            n = len(data)
            ops.append(["median", []])
            expected.append(float(data[n // 2]) if n % 2 else (data[n // 2 - 1] + data[n // 2]) / 2)
    return ops, expected


def _case(name, values, every=1, **kw):
    ops, expected = _replay(values, every)
    return cls(name, "MedianStream", [], ops, expected=expected, **kw, **T)


def tests():
    rng = random.Random(606)
    t = [
        cls("Statement example", "MedianStream", [],
            [["add", [5.0]], ["median", []], ["add", [1.0]], ["median", []], ["add", [9.0]], ["median", []],
             ["add", [2.0]], ["median", []]],
            expected=[None, 5.0, None, 3.0, None, 5.0, None, 3.5], **T),
        cls("Nothing added yet", "MedianStream", [], [["median", []]], expected=[None]),
        cls("One value", "MedianStream", [], [["add", [-2.5]], ["median", []]], expected=[None, -2.5], **T),
        cls("One wild print barely moves the median", "MedianStream", [],
            [["add", [10.0]], ["add", [11.0]], ["add", [9.0]], ["add", [10.0]], ["add", [1000000.0]], ["median", []]],
            expected=[None, None, None, None, None, 10.0], **T),
        _case("Repeated values", [4.0, 4.0, 1.0, 4.0, 4.0, 7.0, 4.0]),
        _case("Arriving in increasing order", [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]),
        _case("Arriving in decreasing order", [8.0, 7.0, 6.0, 5.0, 4.0, 3.0, 2.0, 1.0]),
        _case("Negative and positive values", [-1.5, 2.25, -3.0, 0.5, 0.0, -0.75]),
    ]
    t.append(_case("Random stream #1", [round(rng.gauss(0, 10), 2) for _ in range(60)], hidden=True))
    t.append(_case("Random stream with many repeats", [float(rng.randint(1, 6)) for _ in range(300)], hidden=True))
    t.append(_case("Random stream #2, a query every tenth value",
                   [round(rng.lognormvariate(3, 1), 2) for _ in range(4000)], every=10, hidden=True))
    t.append(_case("A query after every one of 60,000 values (needs O(log n) per add)",
                   [round(rng.gauss(100, 15), 2) for _ in range(60000)], hidden=True))
    return t


def scale(n):
    rng = random.Random(n)
    ops = []
    for _ in range(n):
        ops.append(["add", [round(rng.gauss(100, 15), 2)]])
        ops.append(["median", []])
    return cls(f"n={n}", "MedianStream", [], ops)


# max_single: the profiler stops growing n once a single run takes this many seconds, so a solution in a worse
# complexity class is cut off after a few sizes instead of running into the time limit.
SCALE = {"sizes": [1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000], "label": "n = number of add + median pairs",
         "per_op": True, "max_single": 0.25}
