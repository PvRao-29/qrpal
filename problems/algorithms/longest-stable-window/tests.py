import random
from engine.spec import fn

F = {"tag": "Follow-up"}

EXAMPLE = [10, 12, 11, 15, 14, 13, 13, 16]


def _walk(rng, n, start=10000, steps=(-2, -1, -1, 0, 0, 1, 1, 2)):
    out, p = [], start
    for _ in range(n):
        p += rng.choice(steps)
        out.append(p)
    return out


def _drift(rng, n):
    """A slow climb with jitter: stable runs are long (about limit * 8 ticks), so restarting from every start is slow."""
    return [i // 8 + rng.randint(0, 7) for i in range(n)]


def _brute(prices, limit):
    """Longest stable run by trying every start (independent of the reference). Returns [start, end] or None."""
    best, answer, n = 0, None, len(prices)
    for i in range(n):
        hi = lo = prices[i]
        j = i
        while j < n:
            hi, lo = max(hi, prices[j]), min(lo, prices[j])
            if hi - lo > limit:
                break
            j += 1
        if j - i > best:
            best, answer = j - i, [i, j - 1]
    return answer


def _length(r):
    return 0 if r is None else r[1] - r[0] + 1


def tests():
    rng = random.Random(1414)
    heavy = []    # the large timing tests go last, so a slow solution still gets a verdict on the rest
    t = [
        fn("Statement example", "longest_stable", EXAMPLE, 2, expected=4),
        fn("A limit of zero: the longest run of one price", "longest_stable", [7, 7, 8, 8, 8, 7], 0, expected=3),
        fn("A wide limit: the whole series", "longest_stable", [5, 9, 2, 7], 100, expected=4),
        fn("Slow drift: no single step is large, the run still breaks", "longest_stable", [1, 2, 3, 4, 5, 6], 2,
           expected=3),
        fn("The range is set by a price in the middle of the run", "longest_stable", [5, 1, 5, 5, 5, 9, 5, 5], 3,
           expected=3),
        fn("One price", "longest_stable", [42], 0, expected=1),
        fn("No prices", "longest_stable", [], 5, expected=0),
    ]
    cases = [(_walk(rng, 80), 3), (_walk(rng, 1500), 12), ([rng.randint(0, 9) for _ in range(600)], 4)]
    for i, (prices, limit) in enumerate(cases):
        t.append(fn(f"Random walk #{i + 1}", "longest_stable", prices, limit, expected=_length(_brute(prices, limit)),
                    hidden=True))
    big = _drift(rng, 200000)
    heavy.append(fn("200,000 ticks with long quiet stretches (needs O(n))", "longest_stable", big, 3000, hidden=True))

    t += [
        fn("Follow-up: statement example", "longest_stable_range", EXAMPLE, 2, expected=[3, 6], **F),
        fn("Follow-up: two runs of the same length, return the first", "longest_stable_range", [1, 2, 9, 10], 1,
           expected=[0, 1], **F),
        fn("Follow-up: a later run is longer", "longest_stable_range", [1, 2, 9, 9, 8], 1, expected=[2, 4], **F),
        fn("Follow-up: the whole series", "longest_stable_range", [5, 9, 2, 7], 7, expected=[0, 3], **F),
        fn("Follow-up: one price", "longest_stable_range", [42], 0, expected=[0, 0], **F),
        fn("Follow-up: no prices", "longest_stable_range", [], 5, expected=None, **F),
    ]
    for i, (prices, limit) in enumerate(cases):
        t.append(fn(f"Follow-up: random walk #{i + 1}", "longest_stable_range", prices, limit,
                    expected=_brute(prices, limit), hidden=True, **F))
    heavy.append(fn("Follow-up: 200,000 ticks (needs O(n))", "longest_stable_range", big, 1000, hidden=True, **F))
    return t + heavy


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "longest_stable", _drift(rng, n), n // 64)


# max_single: the profiler stops growing n once a single run takes this many seconds, so a solution in a worse
# complexity class is cut off after a few sizes instead of running into the time limit.
SCALE = {"sizes": [1000, 2000, 4000, 8000, 16000, 32000, 64000], "label": "n = len(prices), limit = n // 64",
         "per_op": False, "max_single": 0.25}
