import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-15}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-15}


def _ar1(rng, n, phi, level=0.0, sd=1.0, digits=4):
    x, out = rng.gauss(0, sd / math.sqrt(1 - phi * phi)), []
    for _ in range(n):
        x = phi * x + rng.gauss(0, sd)
        out.append(round(level + x, digits))
    return out


def tests():
    rng = random.Random(8505)
    ar = _ar1(rng, 120, 0.6)
    ar_odd = _ar1(rng, 97, 0.8)
    level = _ar1(rng, 200, 0.5, level=1e6, sd=0.01, digits=5)
    big = _ar1(rng, 100000, 0.3, digits=3)
    t = [
        # blocks (1,2), (2,3), (3,4): sums 3, 5, 7; two blocks per resample
        fn("Four values, blocks of two: mean", "mbb_mean", [1, 2, 3, 4], 2, expected=2.5, **T),
        fn("Four values, blocks of two: variance", "mbb_variance", [1, 2, 3, 4], 2, expected=1 / 3, **T),
        # k = 3 blocks, the last cut to one value
        fn("Five values, blocks of two: the mean moves", "mbb_mean", [1, 2, 3, 4, 5], 2, expected=2.9, **T),
        fn("Five values, blocks of two: variance", "mbb_variance", [1, 2, 3, 4, 5], 2, expected=0.45, **T),
        fn("The last value is under-sampled", "mbb_mean", [0, 0, 1], 2, expected=1 / 6, **T),
        fn("Three values, blocks of two: variance", "mbb_variance", [0, 0, 1], 2, expected=1 / 36, **T),
        fn("Blocks of one: the i.i.d. bootstrap", "mbb_variance", [1, 2, 3, 4, 5], 1, expected=0.4, **T),
        fn("One block: nothing to resample", "mbb_variance", [0.3, -0.2, 0.5], 3, expected=0.0, **T),
        fn("Block longer than the series", "mbb_variance", [1, 2], 3, expected=None),
        fn("A short return series, blocks of three", "mbb_variance", [0.4, -0.2, 0.1, 0.5, 0.3, -0.6, -0.1, 0.2], 3, **T),
        fn("AR(1) path, blocks of 10", "mbb_variance", ar, 10, hidden=True, **T),
        fn("AR(1) path, blocks of 10: mean", "mbb_mean", ar, 10, hidden=True, **T),
        fn("Odd length, blocks of 7", "mbb_variance", ar_odd, 7, hidden=True, **T),
        fn("Odd length, blocks of 7: mean", "mbb_mean", ar_odd, 7, hidden=True, **T),
        fn("A series at a level of a million", "mbb_variance", level, 8, hidden=True, **T),
        fn("A series at a level of a million: mean", "mbb_mean", level, 8, hidden=True, **T),
        fn("A hundred thousand values, blocks of 50", "mbb_variance", big, 50, hidden=True, **T),
        fn("Few, long blocks", "mbb_variance", ar[:30], 13, hidden=True, **T),
    ]
    t += [
        fn("Follow-up: circular, five values, blocks of two", "cbb_variance", [1, 2, 3, 4, 5], 2, expected=0.4, **F),
        fn("Follow-up: circular, blocks of one", "cbb_variance", [1, 2, 3, 4, 5], 1, expected=0.4, **F),
        # n = 4, b = 2: circular autocovariances of d = (-1.5, -0.5, 0.5, 1.5) are c0 = 1.25, c1 = -0.25:
        # Bartlett (c0 + 2 (1/2) c1) / n
        fn("Follow-up: circular, four values, blocks of two", "cbb_variance", [1, 2, 3, 4], 2,
           expected=(1.25 - 0.25) / 4, **F),
        fn("Follow-up: circular, one block of everything", "cbb_variance", [1, 5, 2], 3, expected=0.0, **F),
        fn("Follow-up: circular, too long", "cbb_variance", [1], 2, expected=None, tag="Follow-up"),
        fn("Follow-up: circular, AR(1) path", "cbb_variance", ar, 10, hidden=True, **F),
        fn("Follow-up: circular, odd length", "cbb_variance", ar_odd, 7, hidden=True, **F),
        fn("Follow-up: circular, at a level of a million", "cbb_variance", level, 8, hidden=True, **F),
        fn("Follow-up: circular, a hundred thousand values", "cbb_variance", big, 50, hidden=True, **F),
    ]
    return t


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "mbb_variance", [round(rng.gauss(0, 1), 3) for _ in range(n)], max(1, n // 20))


SCALE = {"sizes": [2000, 4000, 8000, 16000, 32000, 64000], "label": "n = len(xs), b = n / 20"}
