import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}

EXAMPLE = [
    [[1, 10.0], [4, 10.2], [4, 10.3]],
    [[2, 20.0], [4, 20.5]],
    [],
    [[0, 30.0], [9, 30.1]],
]


def _feeds(rng, k, lo, hi, span):
    """k feeds of lo..hi events each, timestamps drawn from range(span) (so they collide when span is small)."""
    feeds = []
    for _ in range(k):
        times = sorted(rng.randrange(span) for _ in range(rng.randint(lo, hi)))
        feeds.append([[ts, round(rng.uniform(99, 101), 2)] for ts in times])
    return feeds


def tests():
    rng = random.Random(909)
    heavy = []    # the large timing tests go last, so a slow solution still gets a verdict on the rest
    t = [
        fn("Statement example", "merge_feeds", EXAMPLE,
           expected=[[0, 30.0], [1, 10.0], [2, 20.0], [4, 10.2], [4, 10.3], [4, 20.5], [9, 30.1]], **T),
        fn("Ties go by feed, then position, never by value", "merge_feeds", [[[5, 9.0], [5, 1.0]], [[5, 3.0]]],
           expected=[[5, 9.0], [5, 1.0], [5, 3.0]], **T),
        fn("One feed comes back unchanged", "merge_feeds", [[[1, 2.0], [1, 1.0], [3, 0.5]]],
           expected=[[1, 2.0], [1, 1.0], [3, 0.5]], **T),
        fn("One feed entirely after another", "merge_feeds", [[[7, 1.0], [8, 2.0]], [[1, 3.0], [2, 4.0]]],
           expected=[[1, 3.0], [2, 4.0], [7, 1.0], [8, 2.0]], **T),
        fn("No feeds", "merge_feeds", [], expected=[]),
        fn("Only empty feeds", "merge_feeds", [[], [], []], expected=[]),
    ]
    t.append(fn("Random feeds with colliding timestamps", "merge_feeds", _feeds(rng, 5, 0, 12, 15), hidden=True, **T))
    t.append(fn("Random feeds, 40 venues", "merge_feeds", _feeds(rng, 40, 20, 80, 100000), hidden=True, **T))
    t.append(fn("Two long feeds", "merge_feeds", _feeds(rng, 2, 20000, 20000, 10**7), hidden=True, **T))
    heavy.append(fn("10,000 short feeds (needs a heap)", "merge_feeds", _feeds(rng, 10000, 5, 25, 10**7), hidden=True, **T))

    t += [
        fn("Follow-up: statement example", "merge_dedupe", EXAMPLE,
           expected=[[0, 30.0], [1, 10.0], [2, 20.0], [4, 10.2], [9, 30.1]], **F, **T),
        fn("Follow-up: repeats inside one feed", "merge_dedupe", [[[1, 2.0], [1, 1.0], [3, 0.5], [3, 0.6]]],
           expected=[[1, 2.0], [3, 0.5]], **F, **T),
        fn("Follow-up: the lowest feed wins a tie", "merge_dedupe", [[[5, 9.0]], [[5, 3.0], [6, 1.0]], [[6, 2.0]]],
           expected=[[5, 9.0], [6, 1.0]], **F, **T),
        fn("Follow-up: every event at the same instant", "merge_dedupe", [[], [[8, 1.0], [8, 2.0]], [[8, 3.0]]],
           expected=[[8, 1.0]], **F, **T),
        fn("Follow-up: no feeds", "merge_dedupe", [], expected=[], **F),
    ]
    t.append(fn("Follow-up: random feeds with colliding timestamps", "merge_dedupe", _feeds(rng, 6, 0, 15, 20),
                hidden=True, **F, **T))
    t.append(fn("Follow-up: random feeds, 30 venues", "merge_dedupe", _feeds(rng, 30, 50, 100, 2000), hidden=True,
                **F, **T))
    heavy.append(fn("Follow-up: 6,000 short feeds (needs a heap)", "merge_dedupe", _feeds(rng, 6000, 5, 25, 50000),
                hidden=True, **F, **T))
    return t + heavy


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "merge_feeds", _feeds(rng, n, 8, 8, 400 * n))


# max_single: the profiler stops growing n once a single run takes this many seconds, so a solution in a worse
# complexity class is cut off after a few sizes instead of running into the time limit.
SCALE = {"sizes": [125, 250, 500, 1000, 2000, 4000, 8000], "label": "n = number of feeds (8 events each)",
         "per_op": False, "max_single": 0.25}
