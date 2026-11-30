import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def _walk(rng, n, sd=1.0, start=0.0, digits=4):
    x, out = start, []
    for _ in range(n):
        x += rng.gauss(0, sd)
        out.append(round(x, digits))
    return out


def _noise(rng, n, sd=1.0):
    return [round(rng.gauss(0, sd), 4) for _ in range(n)]


def tests():
    rng = random.Random(8507)
    w100 = _walk(rng, 100)
    w500 = _walk(rng, 500, start=50.0)
    n200 = _noise(rng, 200)
    w1500 = _walk(rng, 1500, sd=0.01, start=100.0)
    w20k = _walk(rng, 20000)
    t = [
        # x = 0, 1, 2: bhat = (y_3 - y_1) / 2 = (e_2 + e_3) / 2
        fn("Three points: true slope variance", "rw_slope_variance", [0, 1, 2], 1.0, expected=0.5, **T),
        fn("Three points: what OLS reports", "rw_naive_variance", [0, 1, 2], 1.0, expected=1 / 6, **T),
        fn("Three points: the ratio", "rw_variance_ratio", [0, 1, 2], expected=3.0, **T),
        fn("A four-point trend: true variance", "rw_slope_variance", [0, 1, 2, 3], 2.0, expected=1.36, **T),
        fn("A four-point trend: reported", "rw_naive_variance", [0, 1, 2, 3], 2.0, expected=0.32, **T),
        fn("A four-point trend: ratio", "rw_variance_ratio", [0, 1, 2, 3], expected=4.25, **T),
        fn("Too short", "rw_variance_ratio", [1, 2], expected=None),
        fn("Constant regressor", "rw_slope_variance", [2, 2, 2, 2], 1.0, expected=None),
        fn("A random-walk regressor, n = 100", "rw_variance_ratio", w100, **T),
        fn("An i.i.d. regressor, n = 200", "rw_variance_ratio", n200, hidden=True, **T),
        fn("A random-walk regressor, n = 500: true variance", "rw_slope_variance", w500, 0.5, hidden=True, **T),
        fn("A random-walk regressor, n = 500: reported", "rw_naive_variance", w500, 0.5, hidden=True, **T),
        fn("A price-like walk, n = 1500", "rw_variance_ratio", w1500, hidden=True, **T),
        fn("A long trend", "rw_variance_ratio", list(range(1000)), hidden=True, **T),
        fn("Twenty thousand points", "rw_variance_ratio", w20k, hidden=True, **T),
    ]
    t += [
        # n = 2: Sxx = e_2^2 / 2, Sxy = e_2 f_2 / 2
        fn("Follow-up: two points", "rw_moments", 2, 1.0, 1.0, expected=[0.5, 0.75, 0.25], **F),
        fn("Follow-up: one point", "rw_moments", 1, 1.0, 1.0, expected=[0.0, 0.0, 0.0], **F),
        fn("Follow-up: three points", "rw_moments", 3, 1.0, 1.0, **F),
        fn("Follow-up: different step sizes", "rw_moments", 10, 2.0, 0.5, **F),
        fn("Follow-up: a year of daily data", "rw_moments", 252, 0.01, 0.02, hidden=True, **F),
        fn("Follow-up: a billion steps", "rw_moments", 10 ** 9, 1.0, 1.0, hidden=True, **F),
        fn("Follow-up: random n", "rw_moments", rng.randint(4, 5000), round(rng.uniform(0.1, 3), 3),
           round(rng.uniform(0.1, 3), 3), hidden=True, **F),
    ]
    return t


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "rw_variance_ratio", _walk(rng, n))


SCALE = {"sizes": [5000, 10000, 20000, 40000, 80000, 160000], "label": "n = len(xs)"}
