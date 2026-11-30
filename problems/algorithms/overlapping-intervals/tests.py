import random
from engine.spec import fn

F = {"tag": "Follow-up"}

EXAMPLE = [[8, 9], [1, 4], [2, 3], [4, 6], [3, 5], [12, 15], [9, 9]]


def _positions(rng, n, span, max_len):
    """n holding periods [entry, exit] with integer times, in no particular order."""
    out = []
    for _ in range(n):
        entry = rng.randrange(span)
        out.append([entry, entry + rng.randint(0, max_len)])
    return out


def tests():
    rng = random.Random(1010)
    heavy = []    # the large timing tests go last, so a slow solution still gets a verdict on the rest
    t = [
        fn("Statement example", "merge_intervals", EXAMPLE, expected=[[1, 6], [8, 9], [12, 15]]),
        fn("Touching intervals merge", "merge_intervals", [[1, 4], [4, 6]], expected=[[1, 6]]),
        fn("Neighbouring integers do not touch", "merge_intervals", [[3, 4], [1, 2]], expected=[[1, 2], [3, 4]]),
        fn("One interval inside another", "merge_intervals", [[1, 10], [3, 4]], expected=[[1, 10]]),
        fn("A chain that merges only through the middle one", "merge_intervals", [[1, 3], [6, 9], [2, 7]],
           expected=[[1, 9]]),
        fn("Identical intervals", "merge_intervals", [[2, 5], [2, 5]], expected=[[2, 5]]),
        fn("Zero-length holding periods", "merge_intervals", [[5, 5], [7, 7], [5, 5]], expected=[[5, 5], [7, 7]]),
        fn("No positions", "merge_intervals", [], expected=[]),
    ]
    t.append(fn("Random book, crowded", "merge_intervals", _positions(rng, 40, 60, 8), hidden=True))
    t.append(fn("Random book, sparse", "merge_intervals", _positions(rng, 3000, 100000, 20), hidden=True))
    heavy.append(fn("150,000 positions (needs a sort and one sweep)", "merge_intervals",
                _positions(rng, 150000, 3000000, 12), hidden=True))

    t += [
        fn("Follow-up: statement example", "max_overlap", EXAMPLE, expected=3, **F),
        fn("Follow-up: touching intervals overlap at the shared instant", "max_overlap", [[1, 4], [4, 6]],
           expected=2, **F),
        fn("Follow-up: a relay of touching intervals", "max_overlap", [[1, 2], [2, 3], [3, 4]], expected=2, **F),
        fn("Follow-up: disjoint", "max_overlap", [[1, 2], [3, 4], [5, 6]], expected=1, **F),
        fn("Follow-up: nested", "max_overlap", [[1, 10], [2, 9], [3, 8], [4, 7]], expected=4, **F),
        fn("Follow-up: zero-length periods at one instant", "max_overlap", [[5, 5], [5, 5], [1, 5]], expected=3, **F),
        fn("Follow-up: no positions", "max_overlap", [], expected=0, **F),
    ]
    t.append(fn("Follow-up: random book, crowded", "max_overlap", _positions(rng, 60, 40, 10), hidden=True, **F))
    t.append(fn("Follow-up: random book, medium", "max_overlap", _positions(rng, 4000, 20000, 300), hidden=True, **F))
    heavy.append(fn("Follow-up: 100,000 positions (needs a sweep)", "max_overlap", _positions(rng, 100000, 2000000, 400),
                hidden=True, **F))
    return t + heavy


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "merge_intervals", _positions(rng, n, 20 * n, 12))


# max_single: the profiler stops growing n once a single run takes this many seconds, so a solution in a worse
# complexity class is cut off after a few sizes instead of running into the time limit.
SCALE = {"sizes": [1000, 2000, 4000, 8000, 16000, 32000, 64000], "label": "n = number of intervals",
         "per_op": False, "max_single": 0.25}
