import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-9}
R3 = [1, -2, 3]


def garch_returns(rng, n, omega, alpha, beta, scale=1.0, digits=4):
    """A seeded GARCH(1,1) return path (volatility clustering), started at the long-run variance."""
    s, out = omega / (1 - alpha - beta), []
    for _ in range(n):
        r = math.sqrt(s) * rng.gauss(0, 1)
        out.append(round(scale * r, digits))
        s = omega + alpha * r * r + beta * s
    return out


DAILY = [0.0042, -0.0113, 0.0057, 0.0021, -0.0254, 0.0189, -0.0071, 0.0033, 0.0102, -0.0048]


def tests():
    rng = random.Random(52)
    daily = garch_returns(rng, 750, 2e-6, 0.08, 0.9, digits=5)          # decimal daily returns, ~1% vol
    pct = garch_returns(rng, 2000, 0.05, 0.1, 0.85)                       # percent returns
    hourly = garch_returns(rng, 1200, 0.01, 0.05, 0.93)
    t = [
        fn("Worked example", "ewma_variance", R3, 0.9, 1.0, expected=[1.0, 1.0, 1.3], **T),
        fn("Forecast after the worked example", "ewma_vol_forecast", R3, 0.9, 1.0, 252, expected=math.sqrt(252 * 2.07), **T),
        fn("The first forecast is init", "ewma_variance", [2.5], 0.94, 1.2, expected=[1.2], **T),
        fn("lam = 0 forecasts the last squared return", "ewma_variance", R3, 0.0, 5.0, expected=[5.0, 1.0, 4.0], **T),
        fn("No returns yet: annualise init", "ewma_vol_forecast", [], 0.94, 1.0, 252, expected=math.sqrt(252), **T),
        fn("No returns", "ewma_variance", [], 0.94, 1.0, expected=[]),
        fn("Two weeks of daily returns", "ewma_variance", DAILY, 0.94, 1e-4, **T),
        fn("RiskMetrics forecast on daily returns", "ewma_vol_forecast", daily, 0.94, 1e-4, 252, hidden=True, **T),
        fn("Slow EWMA on percent returns", "ewma_variance", pct, 0.985, 2.0, hidden=True, **T),
        fn("Random lam on hourly returns", "ewma_vol_forecast", hourly, round(rng.uniform(0.8, 0.99), 3), 0.5, 1638,
           hidden=True, **T),
    ]
    a, b = round(rng.uniform(0.03, 0.15), 3), round(rng.uniform(0.75, 0.9), 3)
    t += [
        fn("Follow-up: GARCH worked example", "garch_variance", R3, 0.2, 0.1, 0.7, 2.0, expected=[2.0, 1.7, 1.79], **FU),
        fn("Follow-up: EWMA is GARCH with omega = 0", "garch_variance", R3, 0.0, 0.1, 0.9, 1.0, expected=[1.0, 1.0, 1.3], **FU),
        fn("Follow-up: long-run variance", "garch_long_run", 0.2, 0.1, 0.7, expected=1.0, **FU),
        fn("Follow-up: integrated GARCH has no long run", "garch_long_run", 0.05, 0.25, 0.75, expected=None, tag="Follow-up"),
        fn("Follow-up: one step ahead is sigma2_next", "garch_forecast", 0.2, 0.1, 0.7, 3.0, 1, expected=3.0, **FU),
        fn("Follow-up: three steps ahead", "garch_forecast", 0.2, 0.1, 0.7, 3.0, 3, expected=2.28, **FU),
        fn("Follow-up: integrated GARCH drifts up by omega", "garch_forecast", 0.05, 0.25, 0.75, 2.0, 5, expected=2.2, **FU),
        fn("Follow-up: below the long run, the forecast rises", "garch_forecast", 1.0, 0.1, 0.8, 4.0, 2, expected=4.6, **FU),
        fn("Follow-up: GARCH on daily returns", "garch_variance", daily, 2e-6, 0.08, 0.9, 1e-4, hidden=True, **FU),
        fn("Follow-up: random long run", "garch_long_run", round(rng.uniform(0.01, 0.5), 3), a, b, hidden=True, **FU),
        fn("Follow-up: random forecast, long horizon", "garch_forecast", 0.05, a, b, round(rng.uniform(2, 8), 3),
           rng.randint(20, 500), hidden=True, **FU),
        fn("Follow-up: random forecast, explosive", "garch_forecast", 0.1, 0.3, 0.75, round(rng.uniform(0.5, 2), 3),
           rng.randint(5, 40), hidden=True, **FU),
        fn("Follow-up: random forecast from a calm start", "garch_forecast", round(rng.uniform(0.02, 0.2), 3), 0.07, 0.9,
           round(rng.uniform(0.1, 0.5), 3), rng.randint(5, 60), hidden=True, **FU),
    ]
    return t
