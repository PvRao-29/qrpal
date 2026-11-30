import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
EX = [0.02, -0.01, 0.03, 0.0, 0.01]
TINY, TINY_R = [0, 2, 4], [[0, 1, 2], [0, 0, 1], [1, 2, 2]]


def _tiny_expected():
    """Resample Sharpe ratios sqrt(3/2), 1/sqrt(2), 5/sqrt(2) (by hand: plug-in sds sqrt(8/3), sqrt(8/9), sqrt(8/9))."""
    v = [math.sqrt(1.5), 1 / math.sqrt(2), 5 / math.sqrt(2)]
    m = sum(v) / 3
    return [math.sqrt(1.5), m - math.sqrt(1.5), math.sqrt(sum((x - m) ** 2 for x in v) / 2)]


def _resamples(rng, n, b):
    return [[rng.randrange(n) for _ in range(n)] for _ in range(b)]


def tests():
    rng = random.Random(4610)
    t = [
        # mu = 0.01, m2 = 0.0002, skew 0, kurtosis 1.7, SR = 1/sqrt(2): (1 + 0.7 * 0.5 / 4) / 5 = 0.2175
        fn("Delta method: worked example", "delta_sharpe_se", EX, expected=math.sqrt(0.2175), **T),
        # SR = 1, skew 0, kurtosis 1: (1 - 0 + 0) / 2
        fn("Delta method: two returns", "delta_sharpe_se", [0.0, 2.0], expected=math.sqrt(0.5), **T),
        fn("Delta method: no spread", "delta_sharpe_se", [0.01] * 5, expected=None, **T),
        fn("Delta method: one return", "delta_sharpe_se", [0.01], expected=None, **T),
        fn("Delta method: a year of normal days", "delta_sharpe_se", [round(rng.gauss(0.0006, 0.01), 6) for _ in range(252)], **T),
        fn("Bootstrap: three resamples by hand", "bootstrap_sharpe_se", TINY, TINY_R, expected=_tiny_expected(), **T),
        fn("Bootstrap: no spread", "bootstrap_sharpe_se", [0.01] * 4, [[0, 1, 2, 3]], expected=None, **T),
    ]
    a = [round(rng.gauss(0.0006, 0.01), 6) for _ in range(252)]
    t.append(fn("Bootstrap: a year of normal days", "bootstrap_sharpe_se", a, _resamples(rng, 252, 500), hidden=True, **T))
    # short-volatility-like: small gains, rare large losses (negative skew, fat tails)
    sv = [round(-0.08 if rng.random() < 0.02 else rng.gauss(0.002, 0.004), 6) for _ in range(500)]
    t.append(fn("Delta method: negative skew", "delta_sharpe_se", sv, hidden=True, **T))
    t.append(fn("Bootstrap: negative skew", "bootstrap_sharpe_se", sv, _resamples(rng, 500, 400), hidden=True, **T))
    t.append(fn("Delta method: fat tails", "delta_sharpe_se",
                [round(rng.gauss(0.001, 0.01) / max(0.2, abs(rng.gauss(0, 1))), 6) for _ in range(1000)], hidden=True, **T))
    # numerical stress: a level of 0.05 with a spread of 2e-7; E[r^2] - mu^2 keeps no digits of the variance
    flat = [round(0.05 + rng.gauss(0, 2e-7), 10) for _ in range(300)]
    t.append(fn("Delta method: nearly constant returns", "delta_sharpe_se", flat, hidden=True, **T))
    t.append(fn("Bootstrap: nearly constant returns", "bootstrap_sharpe_se", flat[:60], _resamples(rng, 60, 200),
                hidden=True, **T))

    F = {"tag": "Follow-up"}
    same = [round(rng.gauss(0.001, 0.01), 6) for _ in range(40)]
    t += [
        fn("Follow-up: a strategy against itself", "sharpe_difference", same, same, _resamples(rng, 40, 50),
           expected=[0.0, 0.0, 0.0], **F, **T),
        fn("Follow-up: three days", "sharpe_difference", TINY, [1, 0, 4], TINY_R, **F, **T),
        fn("Follow-up: one side flat", "sharpe_difference", TINY, [1, 1, 1], TINY_R, expected=None, **F, **T),
    ]
    for i, rho in enumerate([0.9, 0.0, -0.5]):
        x = [rng.gauss(0, 1) for _ in range(300)]
        y = [rho * u + math.sqrt(1 - rho * rho) * rng.gauss(0, 1) for u in x]
        r1 = [round(0.0008 + 0.01 * u, 6) for u in x]
        r2 = [round(0.0004 + 0.012 * v, 6) for v in y]
        t.append(fn(f"Follow-up: correlation {rho}, hidden", "sharpe_difference", r1, r2, _resamples(rng, 300, 300),
                    hidden=True, **F, **T))
    return t
