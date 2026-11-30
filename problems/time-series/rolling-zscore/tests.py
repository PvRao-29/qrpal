import math
import random
from engine.spec import fn

R2, R3 = 1 / math.sqrt(2), 1 / math.sqrt(3)


def noise(rng, n, sd=2.0):
    return [round(rng.gauss(0, sd), 3) for _ in range(n)]


def wander(rng, n, level=20.0, pull=0.05, step=0.6):
    """A mean-reverting path around `level` (so magnitudes stay moderate), rounded to 2 decimals."""
    x, out = level, []
    for _ in range(n):
        x += pull * (level - x) + rng.gauss(0, step)
        out.append(round(x, 2))
    return out


def tests():
    rng = random.Random(46)
    return [
        fn("Steady trend", "rolling_zscore", [1, 2, 3, 4, 5], 3, expected=[None, None, 1.0, 1.0, 1.0], float=True),
        fn("Window of two", "rolling_zscore", [1, 3, 3, 2], 2, expected=[None, R2, None, -R2], float=True),
        fn("A spike after a flat stretch", "rolling_zscore", [0, 0, 0, 1], 4, expected=[None, None, None, 1.5], float=True),
        fn("Flat windows have no z-score", "rolling_zscore", [4, 7, 7, 7, 7, 9], 3,
           expected=[None, None, R3, None, None, 2 * R3], float=True),
        fn("Window equal to the whole series", "rolling_zscore", [2, 4, 4, 4, 5, 5, 7, 9], 8,
           expected=[None] * 7 + [math.sqrt(3.5)], float=True),
        fn("A short price series", "rolling_zscore", [10.2, 10.5, 10.1, 9.8, 10.4, 11.0, 10.7, 10.9, 11.4, 10.6], 4, float=True),
        fn("Window longer than the series", "rolling_zscore", [1, 2], 3, expected=[None, None]),
        fn("Empty series", "rolling_zscore", [], 5, expected=[]),
        fn("Noise, window 20", "rolling_zscore", noise(rng, 300), 20, hidden=True, float=True),
        fn("Noise, window 5", "rolling_zscore", noise(rng, 1000), 5, hidden=True, float=True),
        fn("Wandering level, window 60", "rolling_zscore", wander(rng, 800), 60, hidden=True, float=True),
        fn("Small integers with many flat windows", "rolling_zscore", [rng.randint(0, 2) for _ in range(250)], 3, hidden=True, float=True),
        fn("One full window only", "rolling_zscore", noise(rng, 500), 500, hidden=True, float=True),
        fn("Long series, long window", "rolling_zscore", noise(rng, 80000), 20000, hidden=True, tag="Stretch", float=True),
    ]


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "rolling_zscore", noise(rng, n), n // 4)


SCALE = {"sizes": [2000, 4000, 8000, 16000, 32000, 64000], "label": "n = len(xs), window = n / 4"}
