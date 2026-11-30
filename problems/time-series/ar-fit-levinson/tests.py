import random
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-6, "atol": 1e-9}
TREND = [1, 2, 3, 4, 5]
ALT = [1, -1, 1, -1]
RETURNS = [0.4, -0.2, 0.1, 0.5, 0.3, -0.6, -0.1, 0.2, 0.7, 0.0, -0.3, 0.1]


def ar(rng, n, phis, sd=1.0, level=0.0, digits=3, burn=200):
    """A seeded AR(p) path (after a burn-in), shifted to `level` and rounded."""
    p, hist, out = len(phis), [0.0] * len(phis), []
    for t in range(n + burn):
        x = sum(phis[j] * hist[-1 - j] for j in range(p)) + rng.gauss(0, sd)
        hist = hist[1:] + [x]
        if t >= burn:
            out.append(round(level + x, digits))
    return out


def ma1(rng, n, theta, sd=1.0):
    e_prev, out = rng.gauss(0, sd), []
    for _ in range(n):
        e = rng.gauss(0, sd)
        out.append(round(e + theta * e_prev, 3))
        e_prev = e
    return out


def tests():
    rng = random.Random(54)
    ar2 = ar(rng, 600, [0.5, 0.3])
    ar3 = ar(rng, 400, [0.4, -0.3, 0.2], level=100.0, digits=2)
    noise = ar(rng, 12, [], sd=2.0)
    ma = ma1(rng, 800, 0.7)
    big = ar(rng, 3000, [0.2, 0.1, -0.1], digits=4)
    return [
        fn("Autocovariances of a trend", "autocovariances", TREND, 2, expected=[2.0, 0.8, -0.2], **T),
        fn("Lag 0 is the population variance", "autocovariances", [3, 1, 2], 0, expected=[2 / 3], **T),
        fn("Order 1 is the lag-1 autocorrelation", "yule_walker", TREND, 1, expected=[0.4], **T),
        fn("Order 2 by hand", "yule_walker", TREND, 2, expected=[11 / 21, -13 / 42], **T),
        fn("Alternating series, order 3", "yule_walker", ALT, 3, expected=[-5 / 6, 0.0, 1 / 6], **T),
        fn("A short return series, order 3", "yule_walker", RETURNS, 3, **T),
        fn("Constant series", "yule_walker", [4, 4, 4, 4], 1, expected=None),
        fn("Order as long as the series", "yule_walker", [1, 3, 2], 3, expected=None),
        fn("Lag as long as the series", "autocovariances", [1, 3, 2], 3, expected=None),
        fn("AR(2) path, order 2", "yule_walker", ar2, 2, hidden=True, **T),
        fn("AR(3) at a price-like level, order 5", "yule_walker", ar3, 5, hidden=True, **T),
        fn("Every lag of a short series", "yule_walker", noise, 11, hidden=True, **T),
        fn("Autocovariances to lag 20", "autocovariances", ar3, 20, hidden=True, **T),

        fn("Follow-up: PACF of a trend", "pacf", TREND, 2, expected=[0.4, -13 / 42], **FU),
        fn("Follow-up: PACF of an alternating series", "pacf", ALT, 3, expected=[-0.75, -1 / 7, 1 / 6], **FU),
        fn("Follow-up: no lags", "pacf", RETURNS, 0, expected=[], tag="Follow-up"),
        fn("Follow-up: constant series", "pacf", [2, 2, 2], 1, expected=None, tag="Follow-up"),
        fn("Follow-up: PACF of the return series", "pacf", RETURNS, 6, **FU),
        fn("Follow-up: AR(2) cuts off after lag 2", "pacf", ar2, 10, hidden=True, **FU),
        fn("Follow-up: MA(1) decays instead", "pacf", ma, 12, hidden=True, **FU),
        fn("Follow-up: AR(3) at a level, 30 lags", "pacf", ar3, 30, hidden=True, **FU),
        fn("Order 1500", "yule_walker", big, 1500, hidden=True, tag="Stretch", **T),
    ]


def scale(n):
    rng = random.Random(n)
    return fn(f"p={n}", "yule_walker", [round(rng.gauss(0, 1), 4) for _ in range(2 * n)], n)


SCALE = {"sizes": [25, 50, 100, 200, 400, 800], "label": "p = AR order (series of length 2p)"}
