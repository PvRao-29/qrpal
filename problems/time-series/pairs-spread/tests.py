import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-8}
FU = {"tag": "Follow-up"}

X8 = [10, 11, 13, 12, 14, 15, 14, 16]
Y8 = [24, 26, 31, 31, 34, 36, 33, 35]
X5 = [5, 6, 5, 7, 6]
Y5 = [10, 12, 11, 13, 12]
XS = [19.1, 19.6, 20.3, 20.3, 19.4, 18.8, 19.8, 19.8, 20.2, 20.1]
YS = [34.0, 34.4, 35.9, 34.8, 33.8, 33.6, 35.6, 35.3, 35.5, 36.2]
XF = [20.0, 20.4, 19.8, 20.0, 20.2, 20.2, 20.2, 20.2, 20.6, 20.0, 19.6]       # x is stale at t = 4..7
YF = [34.1, 34.7, 33.6, 34.5, 34.0, 33.8, 34.6, 34.4, 34.8, 33.5, 33.1]


def pair(rng, n, a, b, phi, sd_spread, x0=50.0, vol=0.5, drift_b=0.0, flat_every=0):
    """A seeded pair: x is a random walk in price, y = a + b_t x + an AR(1) spread. Rounded to cents.
    drift_b makes the true hedge ratio wander; flat_every > 0 freezes x for short stretches (stale quotes)."""
    x, s, bt, xs, ys = x0, 0.0, b, [], []
    for t in range(n):
        if not (flat_every and t % flat_every < 4):
            x = max(1.0, x + rng.gauss(0, vol))
        s = phi * s + rng.gauss(0, sd_spread)
        bt += rng.gauss(0, drift_b)
        xs.append(round(x, 2))
        ys.append(round(a + bt * x + s, 2))
    return ys, xs


def walks(rng, n):
    """Two independent random walks: any relationship between them is spurious."""
    x, y, xs, ys = 40.0, 60.0, [], []
    for _ in range(n):
        x = max(1.0, x + rng.gauss(0, 0.6))
        y = max(1.0, y + rng.gauss(0, 0.8))
        xs.append(round(x, 2))
        ys.append(round(y, 2))
    return ys, xs


def tests():
    rng = random.Random(53)
    coint = pair(rng, 500, 3.0, 1.4, 0.9, 0.4)
    slow = pair(rng, 300, -2.0, 0.8, 0.97, 0.3, x0=80.0)
    spur = walks(rng, 400)
    short = pair(rng, 60, 1.0, 1.1, 0.5, 0.5, x0=30.0)
    live = pair(rng, 1000, 5.0, 1.2, 0.85, 0.5)
    drifting = pair(rng, 1500, 0.0, 1.5, 0.8, 0.4, drift_b=0.004)
    stale = pair(rng, 200, 2.0, 0.9, 0.7, 0.3, flat_every=25)
    spur2 = walks(rng, 800)
    big = pair(rng, 3000, 10.0, 0.7, 0.9, 0.5, x0=120.0)
    return [
        fn("Worked example: hedge ratio", "hedge_ratio", Y8, X8, expected=2.0, **T),
        fn("Worked example: spread", "spread", Y8, X8, expected=[-1.0, -1.0, 0.0, 2.0, 1.0, 1.0, 0.0, -2.0], **T),
        fn("Worked example: half-life", "spread_half_life", Y8, X8, expected=1.0, **T),
        fn("Hedge ratio by hand", "hedge_ratio", Y5, X5, expected=9 / 7, **T),
        fn("Spread by hand", "spread", Y5, X5, expected=[-4 / 7, 1 / 7, 3 / 7, -1 / 7, 1 / 7], **T),
        fn("A spread that flips sign has no half-life", "spread_half_life", Y5, X5, expected=None),
        fn("Two points: the line goes through both", "spread", [10, 13], [4, 5], expected=[0.0, 0.0], **T),
        fn("Two points are too few for a half-life", "spread_half_life", [10, 13], [4, 5], expected=None),
        fn("Partner never moves", "hedge_ratio", [10, 11, 12], [7, 7, 7], expected=None),
        fn("Cointegrated pair: hedge ratio", "hedge_ratio", *coint, hidden=True, **T),
        fn("Cointegrated pair: half-life", "spread_half_life", *coint, hidden=True, **T),
        fn("Slow pair: spread", "spread", *slow, hidden=True, **T),
        fn("Two unrelated random walks: hedge ratio", "hedge_ratio", *spur, hidden=True, **T),
        fn("Two unrelated random walks: half-life", "spread_half_life", *spur, hidden=True, **T),

        fn("Follow-up: worked example", "rolling_hedge_signal", YS, XS, 4, 1.0, expected=[0, 0, 0, 1, 1, 0, -1, -1, 1, -1], **FU),
        fn("Follow-up: window longer than the data", "rolling_hedge_signal", YS, XS, 11, 1.0, expected=[0] * 10, **FU),
        fn("Follow-up: no data", "rolling_hedge_signal", [], [], 5, 1.0, expected=[], **FU),
        fn("Follow-up: partner quote goes stale", "rolling_hedge_signal", YF, XF, 4, 0.9,
           expected=[0, 0, 0, -1, 1, 1, -1, 0, 0, 1, 0], **FU),
        fn("Follow-up: a short cointegrated pair", "rolling_hedge_signal", *short, 20, 1.5, **FU),
        fn("Follow-up: live-sized pair", "rolling_hedge_signal", *live, 60, 2.0, hidden=True, **FU),
        fn("Follow-up: hedge ratio drifts", "rolling_hedge_signal", *drifting, 120, 1.5, hidden=True, **FU),
        fn("Follow-up: stale partner quotes", "rolling_hedge_signal", *stale, 4, 1.0, hidden=True, **FU),
        fn("Follow-up: unrelated random walks", "rolling_hedge_signal", *spur2, 100, 1.0, hidden=True, **FU),
        fn("Follow-up: long history, long window", "rolling_hedge_signal", *big, 250, 2.0, hidden=True, **FU),
    ]
