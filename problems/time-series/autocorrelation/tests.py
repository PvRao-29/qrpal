import math
import random
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-9}                       # estimator on data
FU = {"tag": "Follow-up", "rtol": 1e-9}               # closed form


def ar1_returns(rng, n, phi, sd, level=0.0, digits=4):
    x, out = 0.0, []
    for _ in range(n):
        x = phi * x + rng.gauss(0, sd)
        out.append(round(level + x, digits))
    return out


RETURNS = [0.4, -0.2, 0.1, 0.5, 0.3, -0.6, -0.1, 0.2, 0.7, 0.0, -0.3, 0.1]


def tests():
    rng = random.Random(45)
    momentum = ar1_returns(rng, 250, 0.3, 1.0)
    reverting = ar1_returns(rng, 400, -0.4, 0.8)
    level = ar1_returns(rng, 150, 0.8, 0.5, level=100.0, digits=2)
    return [
        fn("Trend, lag 1", "autocorr", [1, 2, 3, 4, 5], 1, expected=0.4, **T),
        fn("Trend, lag 2", "autocorr", [1, 2, 3, 4, 5], 2, expected=-0.1, **T),
        fn("Alternating series is not -1", "autocorr", [1, -1, 1, -1], 1, expected=-0.75, **T),
        fn("Lag 0", "autocorr", [3, 1, 2], 0, expected=1.0, **T),
        fn("A short return series", "autocorr", RETURNS, 1, **T),
        fn("Constant series", "autocorr", [5, 5, 5, 5], 1, expected=None),
        fn("Lag as long as the series", "autocorr", [1, 2, 3], 3, expected=None),
        fn("Momentum returns, lag 1", "autocorr", momentum, 1, hidden=True, **T),
        fn("Mean-reverting returns, lag 1", "autocorr", reverting, 1, hidden=True, **T),
        fn("Series at a level of 100, lag 3", "autocorr", level, 3, hidden=True, **T),
        fn("Last possible lag", "autocorr", RETURNS, 11, hidden=True, **T),

        fn("Follow-up: no autocorrelation", "variance_ratio", 0.0, 10, expected=1.0, **FU),
        fn("Follow-up: two periods", "variance_ratio", 0.3, 2, expected=1.3, **FU),
        fn("Follow-up: three periods", "variance_ratio", 0.5, 3, expected=11 / 6, **FU),
        fn("Follow-up: one period", "variance_ratio", 0.7, 1, expected=1.0, **FU),
        fn("Follow-up: a year of daily returns", "variance_ratio", 0.1, 252, **FU),
        fn("Follow-up: root-time rule when uncorrelated", "annualised_vol", 0.01, 0.0, 252, expected=0.01 * math.sqrt(252), **FU),
        fn("Follow-up: two days of momentum", "annualised_vol", 0.02, 0.5, 2, expected=0.02 * math.sqrt(3), **FU),
        fn("Follow-up: annualising with mild momentum", "annualised_vol", 0.01, 0.1, 252, **FU),
        fn("Follow-up: random ratio, momentum", "variance_ratio", round(rng.uniform(0.05, 0.9), 3), rng.randint(3, 60), hidden=True, **FU),
        fn("Follow-up: random ratio, mean reversion", "variance_ratio", round(rng.uniform(-0.9, -0.05), 3), rng.randint(3, 60), hidden=True, **FU),
        fn("Follow-up: random ratio, long horizon", "variance_ratio", round(rng.uniform(-0.5, 0.5), 3), rng.randint(200, 2000), hidden=True, **FU),
        fn("Follow-up: random vol, mean reversion", "annualised_vol", round(rng.uniform(0.005, 0.03), 4), round(rng.uniform(-0.6, -0.05), 3),
           rng.randint(5, 252), hidden=True, **FU),
    ]
