import math
import random
from engine.spec import fn

T = {"rtol": 1e-8, "atol": 1e-10}
FU = {"tag": "Follow-up"}

Y = [-2, -2, -2, -2, 0]
X = [0, -1, 1, 0, 0]


def coint(rng, n, a, b, phi, sd, x0=40.0, xvol=0.5):
    x, s, xs, ys = x0, 0.0, [], []
    for _ in range(n):
        x += rng.gauss(0, xvol)
        s = phi * s + rng.gauss(0, sd)
        xs.append(round(x, 3))
        ys.append(round(a + b * x + s, 3))
    return ys, xs


def walks(rng, n):
    x, y, xs, ys = 20.0, 35.0, [], []
    for _ in range(n):
        x += rng.gauss(0, 0.4)
        y += rng.gauss(0, 0.5)
        xs.append(round(x, 3))
        ys.append(round(y, 3))
    return ys, xs


def tests():
    rng = random.Random(9519)
    c1 = coint(rng, 250, 3.0, 1.5, 0.8, 0.4)
    c2 = coint(rng, 1000, -2.0, 0.6, 0.95, 0.2, x0=70.0)
    c3 = coint(rng, 400, 1.0, 2.2, 0.1, 0.5)                   # a very fast spread: a large lambda_1
    w1 = walks(rng, 300)
    w2 = walks(rng, 800)
    return [
        fn("By hand: two separate one-dimensional problems", "johansen", Y, X, False,
           expected=[0.75, 0.25, 4 * math.log(16 / 3), 4 * math.log(4 / 3)], **T),
        fn("Too short", "johansen", [1, 2, 3], [2, 1, 3], True, expected=None),
        fn("Exactly collinear legs", "johansen", [2 * v for v in c1[1][:50]], c1[1][:50], True, expected=None),
        fn("A cointegrated pair, with a constant", "johansen", *c1, True, **T),
        fn("A cointegrated pair, no constant", "johansen", *c1, False, **T),
        fn("Swapping the series changes nothing", "johansen", c1[1], c1[0], True, **T),
        fn("A very fast spread, hidden", "johansen", *c3, True, hidden=True, **T),
        fn("A slow spread, long history, hidden", "johansen", *c2, True, hidden=True, **T),
        fn("Two unrelated random walks, hidden", "johansen", *w1, True, hidden=True, **T),
        fn("Two unrelated random walks, no constant, hidden", "johansen", *w2, False, hidden=True, **T),

        fn("Follow-up: the strongest direction is pure x", "johansen_hedge", Y, X, False, expected=None, **FU),
        fn("Follow-up: ...and pure y when swapped", "johansen_hedge", X, Y, False, expected=0.0, **FU, **T),
        fn("Follow-up: a cointegrated pair", "johansen_hedge", *c1, True, **FU, **T),
        fn("Follow-up: the same pair swapped", "johansen_hedge", c1[1], c1[0], True, **FU, **T),
        fn("Follow-up: a fast spread, hidden", "johansen_hedge", *c3, True, hidden=True, **FU, **T),
        fn("Follow-up: a slow spread, hidden", "johansen_hedge", *c2, True, hidden=True, **FU, **T),
        fn("Follow-up: unrelated walks, hidden", "johansen_hedge", *w1, True, hidden=True, **FU, **T),
    ]
