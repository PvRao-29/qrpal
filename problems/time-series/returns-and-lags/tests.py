import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
FU = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-12}
LN2 = math.log(2)
PATH = [100, 110, 99, 121]


def prices(rng, n, start=100.0, vol=0.02):
    """A seeded geometric random walk of closing prices, rounded to cents."""
    p, out = start, []
    for _ in range(n):
        out.append(round(p, 2))
        p *= math.exp(rng.gauss(0, vol))
    return out


def tests():
    rng = random.Random(51)
    a = prices(rng, 250)
    b = prices(rng, 500, start=20.0, vol=0.05)
    c = prices(rng, 120, start=3000.0, vol=0.01)
    d = prices(rng, 10000, start=50.0, vol=0.015)
    signal = [round(rng.gauss(0, 1), 3) for _ in range(40)]
    return [
        fn("Simple returns of a short path", "simple_returns", PATH, expected=[None, 0.1, -0.1, 2 / 9], **T),
        fn("Log returns: doubling then halving", "log_returns", [100, 200, 100], expected=[None, LN2, -LN2], **T),
        fn("Log returns of the short path", "log_returns", PATH,
           expected=[None, math.log(1.1), math.log(0.9), math.log(11 / 9)], **T),
        fn("A flat price has zero returns", "simple_returns", [42.5, 42.5, 42.5], expected=[None, 0.0, 0.0], **T),
        fn("One price, no return yet", "simple_returns", [100], expected=[None]),
        fn("No prices", "log_returns", [], expected=[]),
        fn("Lag by one", "lagged", [5, 6, 7, 8], 1, expected=[None, 5, 6, 7]),
        fn("Lag a return series", "lagged", [None, 0.1, -0.1], 1, expected=[None, None, 0.1], **T),
        fn("Lag zero is a copy", "lagged", [5, 6, 7, 8], 0, expected=[5, 6, 7, 8]),
        fn("Lag longer than the series", "lagged", [1.5, 2.5, 3.5], 5, expected=[None, None, None]),
        fn("Simple returns of a random path", "simple_returns", a, hidden=True, **T),
        fn("Log returns of a volatile path", "log_returns", b, hidden=True, **T),
        fn("Lagged signal, random lag", "lagged", signal, rng.randint(2, 9), hidden=True, **T),
        fn("Lagged returns, last possible lag", "lagged", [None] + [round(rng.gauss(0, 0.01), 5) for _ in range(29)], 29,
           hidden=True, **T),

        fn("Follow-up: one period ahead", "forward_returns", PATH, 1, expected=[0.1, -0.1, 2 / 9, None], **FU),
        fn("Follow-up: two periods ahead", "forward_returns", PATH, 2, expected=[-0.01, 0.1, None, None], **FU),
        fn("Follow-up: up 100% then down 50% is flat", "forward_returns", [50, 100, 50, 100], 2,
           expected=[0.0, 0.0, None, None], **FU),
        fn("Follow-up: horizon as long as the series", "forward_returns", [10, 11, 12], 3, expected=[None, None, None],
           tag="Follow-up"),
        fn("Follow-up: weekly horizon on a random path", "forward_returns", c, 5, hidden=True, **FU),
        fn("Follow-up: random horizon", "forward_returns", a, rng.randint(10, 40), hidden=True, **FU),
        fn("Follow-up: long path, next period", "forward_returns", d, 1, hidden=True, **FU),
    ]
