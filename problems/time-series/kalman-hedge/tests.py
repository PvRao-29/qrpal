import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
FU = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-12}


def pair(rng, n, q, r, beta, x0=50.0, xvol=0.5, zero_every=0):
    """A seeded draw from the model: beta drifts with step variance q, y = beta x + noise of variance r.
    x is a price-like random walk (or, with x0 = 0, i.i.d. factor returns); zero_every > 0 sets some x to 0."""
    x, xs, ys = x0, [], []
    for t in range(n):
        beta += rng.gauss(0, math.sqrt(q))
        x = x + rng.gauss(0, xvol) if x0 else rng.gauss(0, xvol)
        xt = 0.0 if zero_every and t % zero_every == 0 else round(x, 4)
        xs.append(xt)
        ys.append(round(beta * xt + rng.gauss(0, math.sqrt(r)), 4))
    return ys, xs


def batch_static(y, x, r, beta0, p0):
    """q = 0: beta never moves, so after t points the posterior is a Bayesian regression through the origin."""
    prec, num, bs, ps = 1 / p0, beta0 / p0, [], []
    for yt, xt in zip(y, x):
        prec += xt * xt / r
        num += xt * yt / r
        bs.append(num / prec)
        ps.append(1 / prec)
    return [bs, ps]


def tests():
    rng = random.Random(55)
    prices = pair(rng, 500, 1e-4, 0.25, 1.5)
    factor = pair(rng, 750, 1e-3, 1e-4, 0.9, x0=0, xvol=0.01)
    static = pair(rng, 40, 0.0, 0.5, 0.7, x0=20.0)
    gappy = pair(rng, 200, 5e-4, 0.1, 1.2, x0=30.0, zero_every=7)
    long = pair(rng, 5000, 2e-5, 0.3, 2.0, x0=100.0, xvol=0.8)
    small = pair(rng, 12, 0.01, 0.2, 1.0, x0=10.0)
    return [
        fn("x = 1 is the level filter", "kalman_beta", [3, 0], [1, 1], 1, 1, 0, 1, expected=[[2.0, 0.75], [2 / 3, 0.625]], **T),
        fn("Static beta, two points by hand", "kalman_beta", [2, 3], [1, 2], 0, 1, 0, 1, expected=[[1.0, 4 / 3], [0.5, 1 / 6]], **T),
        fn("x = 0 teaches nothing", "kalman_beta", [5], [0], 0.5, 1, 2, 1, expected=[[2.0], [1.5]], **T),
        fn("Certain prior, no drift", "kalman_beta", [4, -1], [2, 3], 0, 1, 1.5, 0, expected=[[1.5, 1.5], [0.0, 0.0]], **T),
        fn("Certain prior, then it drifts", "kalman_beta", [7], [2], 1, 1, 3, 0, expected=[[3.4], [0.2]], **T),
        fn("Static beta is recursive least squares", "kalman_beta", *static, 0, 0.5, 0, 4,
           expected=batch_static(*static, 0.5, 0, 4), **T),
        fn("A dozen noisy prices", "kalman_beta", *small, 0.01, 0.2, 1.0, 0.5, **T),
        fn("No data", "kalman_beta", [], [], 1, 1, 0, 1, expected=[[], []]),
        fn("Hedge on prices, slow drift", "kalman_beta", *prices, 1e-4, 0.25, 1.0, 1.0, hidden=True, **T),
        fn("Beta to a factor return", "kalman_beta", *factor, 1e-3, 1e-4, 1.0, 0.25, hidden=True, **T),
        fn("Days with no partner print", "kalman_beta", *gappy, 5e-4, 0.1, 0.0, 2.0, hidden=True, **T),
        fn("Long history", "kalman_beta", *long, 2e-5, 0.3, 1.5, 1.0, hidden=True, **T),

        fn("Follow-up: innovations by hand", "innovations", [2, 3], [1, 2], 0, 1, 0, 1, expected=[math.sqrt(2), 1 / math.sqrt(3)], **FU),
        fn("Follow-up: x = 0 innovation is y / sqrt(r)", "innovations", [5], [0], 0.5, 1, 2, 1, expected=[5.0], **FU),
        fn("Follow-up: level-filter innovations", "innovations", [3, 0], [1, 1], 1, 1, 0, 1,
           expected=[3 / math.sqrt(3), -2 / math.sqrt(8 / 3)], **FU),
        fn("Follow-up: a dozen noisy prices", "innovations", *small, 0.01, 0.2, 1.0, 0.5, **FU),
        fn("Follow-up: no data", "innovations", [], [], 1, 1, 0, 1, expected=[], tag="Follow-up"),
        fn("Follow-up: right model on prices", "innovations", *prices, 1e-4, 0.25, 1.0, 1.0, hidden=True, **FU),
        fn("Follow-up: q far too small", "innovations", *prices, 1e-8, 0.25, 1.0, 1.0, hidden=True, **FU),
        fn("Follow-up: days with no partner print", "innovations", *gappy, 5e-4, 0.1, 0.0, 2.0, hidden=True, **FU),
        fn("Follow-up: long history", "innovations", *long, 2e-5, 0.3, 1.5, 1.0, hidden=True, **FU),
    ]
