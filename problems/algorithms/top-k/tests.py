import random
from engine.spec import fn, cls

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}


def _sizes(rng, n):
    """Trade notionals: heavy-tailed, two decimals, with repeats."""
    return [round(rng.lognormvariate(8, 1.5), 2) for _ in range(n)]


def _stream(values, k, every=1):
    """add each value, asking for the current top k after every `every`-th one. Expected is known by sorting."""
    ops, expected, seen = [], [], []
    for i, v in enumerate(values):
        ops.append(["add", [v]])
        expected.append(None)
        seen.append(v)
        if (i + 1) % every == 0:
            ops.append(["current", []])
            expected.append(sorted(seen, reverse=True)[:k])
    return ops, expected


def _case(name, k, values, every=1, **kw):
    ops, expected = _stream(values, k, every)
    return cls(name, "TopK", [k], ops, expected=expected, **kw, **F, **T)


def tests():
    rng = random.Random(505)
    heavy = []    # the large timing tests go last, so a slow solution still gets a verdict on the rest
    t = [
        fn("Statement example", "top_k", [5.0, 1.0, 9.0, 3.0, 9.0, 7.0], 3, expected=[9.0, 9.0, 7.0], **T),
        fn("k of zero", "top_k", [5.0, 1.0], 0, expected=[]),
        fn("k larger than the list: everything, sorted", "top_k", [2.0, 8.0, 5.0], 10, expected=[8.0, 5.0, 2.0], **T),
        fn("k equal to the length", "top_k", [1.5, -2.0, 0.0], 3, expected=[1.5, 0.0, -2.0], **T),
        fn("Negative values", "top_k", [-3.0, -1.0, -7.0, -2.0], 2, expected=[-1.0, -2.0], **T),
        fn("All equal", "top_k", [4.0, 4.0, 4.0, 4.0], 2, expected=[4.0, 4.0], **T),
        fn("Empty list", "top_k", [], 3, expected=[]),
    ]
    for i, (n, k) in enumerate([(60, 5), (3000, 40)]):
        v = _sizes(rng, n)
        t.append(fn(f"Random trades #{i + 1}", "top_k", v, k, expected=sorted(v, reverse=True)[:k], hidden=True, **T))
    v = _sizes(rng, 200000)
    t.append(fn("A long tape, k = 10", "top_k", v, 10, expected=sorted(v, reverse=True)[:10], hidden=True, **T))
    v = _sizes(rng, 200000)
    heavy.append(fn("A long tape, k = half of it (needs a heap or a sort)", "top_k", v, 100000,
                expected=sorted(v, reverse=True)[:100000], hidden=True, **T))

    t += [
        cls("Follow-up: statement example", "TopK", [2],
            [["add", [4.0]], ["add", [1.0]], ["current", []], ["add", [6.0]], ["current", []], ["add", [5.0]],
             ["current", []]],
            expected=[None, None, [4.0, 1.0], None, [6.0, 4.0], None, [6.0, 5.0]], **F, **T),
        cls("Follow-up: nothing added yet", "TopK", [3], [["current", []]], expected=[[]], **F),
        cls("Follow-up: fewer than k values so far", "TopK", [5], [["add", [2.0]], ["add", [9.0]], ["current", []]],
            expected=[None, None, [9.0, 2.0]], **F, **T),
        _case("Follow-up: k = 1 is a running maximum", 1, [3.0, 1.0, 4.0, 1.0, 5.0, 9.0, 2.0, 6.0]),
        _case("Follow-up: repeated values", 3, [7.0, 7.0, 2.0, 7.0, 7.0, 1.0, 8.0]),
    ]
    t.append(_case("Follow-up: random stream #1", 4, _sizes(rng, 80), every=3, hidden=True))
    t.append(_case("Follow-up: random stream #2", 25, _sizes(rng, 1500), every=50, hidden=True))
    # 50,000 adds, each followed by a query: re-sorting everything seen so far on every query is far too slow
    values = _sizes(rng, 50000)
    ops, expected, top = [], [], []
    for v in values:
        ops += [["add", [v]], ["current", []]]
        top = sorted(top + [v], reverse=True)[:3]
        expected += [None, top]
    heavy.append(cls("Follow-up: a query after every one of 50,000 trades (needs O(k) memory)", "TopK", [3], ops,
                 expected=expected, hidden=True, **F, **T))
    return t + heavy


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "top_k", _sizes(rng, n), 10)


# max_single: the profiler stops growing n once a single run takes this many seconds, so a solution in a worse
# complexity class is cut off after a few sizes instead of running into the time limit.
SCALE = {"sizes": [2000, 4000, 8000, 16000, 32000, 64000, 128000], "label": "n = len(values), k = 10",
         "per_op": False, "max_single": 0.25}
