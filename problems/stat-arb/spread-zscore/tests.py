import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
FU = {"tag": "Follow-up"}
R3 = 1 / math.sqrt(3)

Y = [10, 11, 13, 12, 15, 14]
X = [5, 5, 6, 6, 7, 7]


def pair(rng, n, beta, phi, sd):
    x, s, xs, ys = 40.0, 0.0, [], []
    for _ in range(n):
        x += rng.gauss(0, 0.4)
        s = phi * s + rng.gauss(0, sd)
        xs.append(round(x, 2))
        ys.append(round(beta * x + 5 + s, 2))
    return ys, xs


def tests():
    rng = random.Random(9503)
    p1 = pair(rng, 60, 1.25, 0.8, 0.3)
    p2 = pair(rng, 2000, 0.7, 0.95, 0.2)
    p3 = pair(rng, 500, 2.1, 0.5, 0.5)
    ints_y = [rng.choice([3, 4, 5]) for _ in range(80)]       # integer spreads with flat stretches
    for i in range(10, 16):
        ints_y[i] = 4
    zeros = [0] * 80
    return [
        fn("Worked example, today included", "spread_zscores", Y, X, 2, 3, True,
           expected=[None, None, R3, -2 * R3, R3, -R3], **T),
        fn("Worked example, today excluded", "spread_zscores", Y, X, 2, 3, False,
           expected=[None, None, None, -2 * R3, R3, -2 * R3], **T),
        fn("A flat past window has no scale", "spread_zscores", [1, 1, 1, 3], [0, 0, 0, 0], 1.5, 3, False,
           expected=[None, None, None, None]),
        fn("...but today in the window caps the score", "spread_zscores", [1, 1, 1, 3], [0, 0, 0, 0], 1.5, 3, True,
           expected=[None, None, None, 2 * R3], **T),
        fn("Window of two, included: always 1/sqrt(2)", "spread_zscores", [0, 1, 3, 2], [0, 0, 0, 0], 1, 2, True,
           expected=[None, 1 / math.sqrt(2), 1 / math.sqrt(2), -1 / math.sqrt(2)], **T),
        fn("Window longer than the data", "spread_zscores", Y, X, 2, 7, True, expected=[None] * 6),
        fn("No data", "spread_zscores", [], [], 1.0, 5, False, expected=[]),
        fn("A cointegrated pair, included", "spread_zscores", *p1, 1.25, 20, True, **T),
        fn("A cointegrated pair, excluded", "spread_zscores", *p1, 1.25, 20, False, **T),
        fn("Integer spread with flat stretches, hidden", "spread_zscores", ints_y, zeros, 0, 5, False, hidden=True, **T),
        fn("Integer spread with flat stretches, included, hidden", "spread_zscores", ints_y, zeros, 0, 5, True, hidden=True, **T),
        fn("Long history, hidden", "spread_zscores", *p2, 0.7, 120, False, hidden=True, **T),
        fn("Long history, included, hidden", "spread_zscores", *p2, 0.7, 120, True, hidden=True, **T),
        fn("Fast spread, hidden", "spread_zscores", *p3, 2.1, 10, False, hidden=True, **T),

        fn("Follow-up: a one-sigma day, window 4", "inclusive_z", 1.0, 4, expected=0.75 / math.sqrt(2.75 / 3), **FU, **T),
        fn("Follow-up: a three-sigma day, window 10", "inclusive_z", 3.0, 10, **FU, **T),
        fn("Follow-up: zero stays zero", "inclusive_z", 0.0, 5, expected=0.0, **FU, **T),
        fn("Follow-up: negative scores", "inclusive_z", -2.0, 3, **FU, **T),
        fn("Follow-up: the cap, window 4", "max_abs_z", 4, expected=1.5, **FU, **T),
        fn("Follow-up: the cap, window 2", "max_abs_z", 2, expected=1 / math.sqrt(2), **FU, **T),
        fn("Follow-up: the cap, window 20", "max_abs_z", 20, **FU, **T),
        fn("Follow-up: a ten-sigma day, window 20, hidden", "inclusive_z", 10.0, 20, hidden=True, **FU, **T),
        fn("Follow-up: a huge day, window 60, hidden", "inclusive_z", 1e6, 60, hidden=True, **FU, **T),
        fn("Follow-up: the cap, window 250, hidden", "max_abs_z", 250, hidden=True, **FU, **T),
    ]
