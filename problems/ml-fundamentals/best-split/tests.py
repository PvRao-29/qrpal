import random
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-6, "atol": 1e-9}


def _noise(rng, n, levels=None):
    """Unstructured data. With `levels`, x takes only that many distinct values, so most rows share their x."""
    if levels:
        x = [rng.randrange(levels) * 0.5 - 1.0 for _ in range(n)]
    else:
        x = [round(rng.uniform(-3, 3), 2) for _ in range(n)]
    y = [round(rng.gauss(0, 2), 2) for _ in range(n)]
    return x, y


def _step(rng, n, where, jump, noise):
    """A level shift of size `jump` at x = where, buried in noise: what a split is meant to find."""
    x = [round(rng.uniform(-5, 5), 4) for _ in range(n)]
    y = [round((jump if v >= where else 0.0) + rng.gauss(0, noise), 3) for v in x]
    return x, y


def tests():
    rng = random.Random(151)
    t = [
        fn("A perfect step", "best_split", [1, 2, 3, 4], [1, 1, 5, 5], expected=[2.5, 0.0], **T),
        fn("Rows come unsorted", "best_split", [3, 1, 2], [5, 1, 2], expected=[2.5, 0.5], **T),
        fn("Repeated x values: one candidate", "best_split", [1, 1, 2, 2], [0, 4, 1, 9], expected=[1.5, 40.0], **T),
        fn("Repeated x values: two candidates", "best_split", [1, 1, 2, 2, 3, 3], [0, 2, 10, 12, 11, 13], expected=[1.5, 7.0], **T),
        fn("An exact tie goes to the smaller threshold", "best_split", [1, 2, 3], [0, 1, 0], expected=[1.5, 0.5], **T),
        fn("Constant targets: every candidate ties at zero", "best_split", [1, 2, 3], [4, 4, 4], expected=[1.5, 0.0], **T),
        fn("Negative and fractional values", "best_split", [-1.5, 0.5, 0.5, 2.0], [2.0, -1.0, -3.0, 4.0], expected=[1.25, 38 / 3], **T),
        fn("Two rows", "best_split", [5, 3], [1, 2], expected=[4.0, 0.0], **T),
        fn("Constant x: nothing to split on", "best_split", [2, 2, 2], [1, 5, 9], expected=None),
        fn("A single row", "best_split", [7], [3], expected=None),
        fn("Gain of a perfect step", "split_gain", [1, 2, 3, 4], [1, 1, 5, 5], expected=16.0, **FU),
        fn("Gain with unsorted rows", "split_gain", [3, 1, 2], [5, 1, 2], expected=49 / 6, **FU),
        fn("Gain with repeated x values", "split_gain", [1, 1, 2, 2], [0, 4, 1, 9], expected=9.0, **FU),
        fn("Gain when no split exists", "split_gain", [2, 2, 2], [1, 5, 9], expected=0.0, **FU),
        fn("Gain with constant targets", "split_gain", [1, 2, 3], [4, 4, 4], expected=0.0, **FU),
    ]
    t.append(fn("Random data, 12 rows", "best_split", *_noise(rng, 12), hidden=True, **T))
    t.append(fn("Random data with many repeated x values", "best_split", *_noise(rng, 40, levels=6), hidden=True, **T))
    t.append(fn("Random data, 200 rows", "best_split", *_noise(rng, 200), hidden=True, **T))
    t.append(fn("A level shift in noise, 1,000 rows", "best_split", *_step(rng, 1000, 1.3, 2.0, 1.0), hidden=True, **T))
    t.append(fn("A symmetric tie (smaller threshold)", "best_split", [10, 20, 30, 40], [0, 3, 3, 0], expected=[15.0, 6.0], hidden=True, **T))
    t.append(fn("A symmetric tie, rows shuffled", "best_split", [40, 10, 30, 20], [0, 0, 3, 3], expected=[15.0, 6.0], hidden=True, **T))
    t.append(fn("Gain: random data, 15 rows", "split_gain", *_noise(rng, 15), hidden=True, **FU))
    t.append(fn("Gain: random data with repeated x values", "split_gain", *_noise(rng, 60, levels=9), hidden=True, **FU))
    t.append(fn("Gain: a level shift in noise, 2,000 rows", "split_gain", *_step(rng, 2000, -2.0, 1.0, 1.5), hidden=True, **FU))
    t.append(fn("200,000 rows (needs one sorted pass)", "best_split", *_step(rng, 200000, 0.7, 1.0, 1.0), hidden=True, **T))
    t.append(fn("Gain: 100,000 rows (needs one sorted pass)", "split_gain", *_step(rng, 100000, -1.1, 0.5, 1.0), hidden=True, **FU))
    return t


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "best_split", *_step(rng, n, 0.7, 1.0, 1.0))


SCALE = {"sizes": [2000, 4000, 8000, 16000, 32000, 64000], "label": "n = len(x)", "per_op": False}
