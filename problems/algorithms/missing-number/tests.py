import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def _feed(rng, n, gone):
    """The numbers 1..n without the ones in `gone`, shuffled."""
    nums = [v for v in range(1, n + 1) if v not in gone]
    rng.shuffle(nums)
    return nums


def tests():
    rng = random.Random(11)
    heavy = []    # the large timing tests go last, so a slow solution still gets a verdict on the rest
    t = [
        fn("Statement example", "missing", [3, 1, 5, 2], 5, expected=4),
        fn("One packet, and it is the one that is gone", "missing", [], 1, expected=1),
        fn("The first is missing", "missing", [2, 3], 3, expected=1),
        fn("The last is missing", "missing", [2, 1, 3], 4, expected=4),
        fn("Arrived in order", "missing", [1, 2, 3, 4, 5, 6, 8, 9, 10], 10, expected=7),
        fn("Follow-up: statement example", "two_missing", [4, 1, 6, 3], 6, expected=[2, 5], **F),
        fn("Follow-up: nothing arrived", "two_missing", [], 2, expected=[1, 2], **F),
        fn("Follow-up: neighbours", "two_missing", [5, 1, 2], 5, expected=[3, 4], **F),
        fn("Follow-up: the first and the last", "two_missing", [3, 2, 4], 5, expected=[1, 5], **F),
        fn("Follow-up: the two smallest", "two_missing", [6, 3, 7, 5, 4], 7, expected=[1, 2], **F),
    ]
    # every expected value below is known by construction (it is the number that was left out)
    for i, n in enumerate([60, 999, 5000]):
        gone = rng.randint(1, n)
        t.append(fn(f"Random feed #{i + 1}", "missing", _feed(rng, n, {gone}), n, expected=gone, hidden=True))
    big = 300000
    heavy.append(fn("Long feed, gap near the end (needs one pass)", "missing", _feed(rng, big, {big - 1234}), big,
                expected=big - 1234, hidden=True))
    heavy.append(fn("Long feed, gap near the start (needs one pass)", "missing", _feed(rng, big, {4321}), big,
                expected=4321, hidden=True))
    for i, n in enumerate([40, 1000, 5001]):
        a, b = sorted(rng.sample(range(1, n + 1), 2))
        t.append(fn(f"Follow-up: random feed #{i + 1}", "two_missing", _feed(rng, n, {a, b}), n, expected=[a, b],
                    hidden=True, **F))
    n = 2000
    t.append(fn("Follow-up: gaps next to each other in the middle", "two_missing", _feed(rng, n, {1000, 1001}), n,
                expected=[1000, 1001], hidden=True, **F))
    a, b = 77777, big - 5
    heavy.append(fn("Follow-up: long feed (needs one pass)", "two_missing", _feed(rng, big, {a, b}), big, expected=[a, b],
                hidden=True, **F))
    return t + heavy


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "missing", _feed(rng, n, {n // 2 + 1}), n)


# max_single: the profiler stops growing n once a single run takes this many seconds, so a solution in a worse
# complexity class is cut off after a few sizes instead of running into the time limit.
SCALE = {"sizes": [4000, 8000, 16000, 32000, 64000, 128000], "label": "n = highest sequence number",
         "per_op": False, "max_single": 0.25}
