import math
import random
from engine.spec import fn

T = {"rtol": 1e-8, "atol": 1e-9}
FU = {"tag": "Follow-up"}

X10 = [10, 11, 13, 12, 14, 15, 14, 16, 17, 16]
Y10 = [21, 23, 26, 25, 29, 31, 28, 33, 34, 33]


def coint_pair(rng, n, a, b, phis, sd, x0=50.0):
    """x a random walk, y = a + b x + an AR(p) spread with coefficients phis. Rounded to cents."""
    x, hist, xs, ys = x0, [0.0] * len(phis), [], []
    for _ in range(n):
        x += rng.gauss(0, 0.5)
        s = sum(p * h for p, h in zip(phis, hist)) + rng.gauss(0, sd)
        hist = [s] + hist[:-1]
        xs.append(round(x, 2))
        ys.append(round(a + b * x + s, 2))
    return ys, xs


def walks(rng, n):
    x, y, xs, ys = 30.0, 45.0, [], []
    for _ in range(n):
        x += rng.gauss(0, 0.4)
        y += rng.gauss(0, 0.6)
        xs.append(round(x, 2))
        ys.append(round(y, 2))
    return ys, xs


def series(rng, n, phi, x0=0.0):
    v, out = x0, []
    for _ in range(n):
        v = phi * v + rng.gauss(0, 1)
        out.append(round(v, 3))
    return out


def tests():
    rng = random.Random(9507)
    c1 = coint_pair(rng, 250, 2.0, 1.3, [0.8], 0.4)
    c2 = coint_pair(rng, 500, -1.0, 0.7, [1.2, -0.35], 0.3, x0=80.0)     # AR(2) spread: lags matter
    c3 = coint_pair(rng, 1000, 5.0, 2.2, [0.97], 0.3)                    # slow reversion
    w1 = walks(rng, 300)
    w2 = walks(rng, 800)
    rw = [round(v, 3) for v in series(rng, 400, 1.0)]
    ar = series(rng, 300, 0.6)
    lvl = [round(100 + v, 3) for v in series(rng, 400, 0.9)]
    return [
        fn("ADF by hand, no lags", "adf_stat", [1, -1, 2, 0], 0, expected=-1.5 * math.sqrt(24 / 7), **T),
        fn("A perfect geometric decay has no statistic", "adf_stat", [8, 4, 2, 1, 0.5], 0, expected=None),
        fn("...nor with a lag", "adf_stat", [8, 4, 2, 1, 0.5, 0.25, 0.125], 1, expected=None),
        fn("Too few rows for the lags", "adf_stat", [1, -1, 2, 0, 3], 2, expected=None),
        fn("Worked example, no lags", "engle_granger", Y10, X10, 0, **T),
        fn("Worked example, one lag", "engle_granger", Y10, X10, 1, **T),
        fn("Legs exactly collinear", "engle_granger", [3, 5, 7, 9, 11], [1, 2, 3, 4, 5], 0, expected=None),
        fn("Partner never moves", "engle_granger", [3, 5, 4, 6], [2, 2, 2, 2], 0, expected=None),
        fn("A cointegrated pair", "engle_granger", *c1, 0, **T),
        fn("A cointegrated pair, two lags", "engle_granger", *c1, 2, **T),
        fn("ADF of a random walk", "adf_stat", rw, 1, **T),
        fn("AR(2) spread, no lags, hidden", "engle_granger", *c2, 0, hidden=True, **T),
        fn("AR(2) spread, two lags, hidden", "engle_granger", *c2, 2, hidden=True, **T),
        fn("Slow reversion, long history, hidden", "engle_granger", *c3, 1, hidden=True, **T),
        fn("Two unrelated random walks, hidden", "engle_granger", *w1, 0, hidden=True, **T),
        fn("Two unrelated random walks, three lags, hidden", "engle_granger", *w2, 3, hidden=True, **T),
        fn("ADF of a stationary series, hidden", "adf_stat", ar, 0, hidden=True, **T),

        fn("Follow-up: by hand with a constant", "adf_stat_const", [1, -1, 2, 0, 1], 0, expected=-3 * math.sqrt(2), **FU, **T),
        fn("Follow-up: a mean-reverting level far from zero", "adf_stat_const", lvl, 1, **FU, **T),
        fn("Follow-up: ...which looks like a unit root without the constant", "adf_stat", lvl, 1, **FU, **T),
        fn("Follow-up: a random walk, hidden", "adf_stat_const", rw, 0, hidden=True, **FU, **T),
        fn("Follow-up: a stationary series, two lags, hidden", "adf_stat_const", ar, 2, hidden=True, **FU, **T),
    ]
