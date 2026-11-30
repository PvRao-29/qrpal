import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def _series(rng, n, mu, sd):
    return [round(max(-0.9, rng.gauss(mu, sd)), 4) + 0.0 for _ in range(n)]      # + 0.0 turns -0.0 into 0.0


def tests():
    rng = random.Random(202)
    t = [
        # s^2 = 0.001 / 4 = 0.00025; sqrt(0.00025 * 12)
        fn("Five monthly returns", "annual_vol", [0.02, -0.01, 0.03, 0.0, 0.01], 12, expected=math.sqrt(0.003), **T),
        fn("Three daily returns", "annual_vol", [0.01, 0.02, 0.03], 252, expected=0.01 * math.sqrt(252), **T),
        # deviations +-0.05 from the mean 0.01: s^2 = 12 * 0.0025 / 11, times 12
        fn("Twelve months alternating +6% and -4%", "annual_vol", [0.06, -0.04] * 6, 12,
           expected=0.6 / math.sqrt(11), **T),
        fn("Two returns", "annual_vol", [0.03, -0.01], 4, expected=0.04 * math.sqrt(2), **T),
        fn("Constant returns have no volatility", "annual_vol", [0.01, 0.01, 0.01], 252, expected=0.0, **T),
        fn("One return", "annual_vol", [0.01], 252, expected=None),
        fn("No returns", "annual_vol", [], 12, expected=None),
    ]
    for i, (n, p, mu, sd) in enumerate([(60, 12, 0.008, 0.03), (250, 252, 0.0006, 0.01), (40, 4, -0.01, 0.06),
                                        (104, 52, 0.002, 0.02)]):
        t.append(fn(f"Random series #{i + 1}", "annual_vol", _series(rng, n, mu, sd), p, hidden=True, **T))
    t.append(fn("Ten years of daily returns", "annual_vol", _series(rng, 2520, 0.0004, 0.012), 252, hidden=True, **T))

    t += [
        fn("Follow-up: +10% then -10%", "up_down_net", 0.1, expected=-0.01, **F),
        fn("Follow-up: +50% then -50%", "up_down_net", 0.5, expected=-0.25, **F),
        fn("Follow-up: no move", "up_down_net", 0.0, expected=0.0, **F),
        fn("Follow-up: a tiny move", "up_down_net", 1e-6, expected=-1e-12, hidden=True, **F),     # (1 + x)(1 - x) - 1 cancels
        fn("Follow-up: doubling then halving", "geometric_mean_return", [1.0, -0.5], expected=0.0, **F),
        fn("Follow-up: steady 10%", "geometric_mean_return", [0.1, 0.1, 0.1], expected=0.1, **F),
        fn("Follow-up: wiped out", "geometric_mean_return", [0.2, -1.0, 0.3], expected=None, tag="Follow-up"),
        fn("Follow-up: empty", "geometric_mean_return", [], expected=None, tag="Follow-up"),
        # the pairs: returns m + s and m - s (mean m, two-point sd s), exact geometric mean then the estimate
        fn("Follow-up: 1x, exact (+6%, -4%)", "geometric_mean_return", [0.06, -0.04],
           expected=math.sqrt(1.0176) - 1, **F),
        fn("Follow-up: 1x, estimate (mean 0.01, sd 0.05)", "drag_estimate", 0.01, 0.05, expected=0.00875, **F),
        fn("Follow-up: 4x leverage, exact (+24%, -16%)", "geometric_mean_return", [0.24, -0.16],
           expected=math.sqrt(1.0416) - 1, **F),
        fn("Follow-up: 4x leverage, estimate (mean 0.04, sd 0.20)", "drag_estimate", 0.04, 0.2, expected=0.02, **F),
        fn("Follow-up: 8x leverage, exact (+48%, -32%)", "geometric_mean_return", [0.48, -0.32],
           expected=math.sqrt(1.0064) - 1, **F),
        fn("Follow-up: 8x leverage, estimate (mean 0.08, sd 0.40)", "drag_estimate", 0.08, 0.4, expected=0.0, **F),
        fn("Follow-up: 10x leverage, exact (+60%, -40%)", "geometric_mean_return", [0.6, -0.4],
           expected=math.sqrt(0.96) - 1, **F),
        fn("Follow-up: 10x leverage, estimate (mean 0.10, sd 0.50)", "drag_estimate", 0.1, 0.5, expected=-0.025, **F),
    ]
    for i in range(2):
        t.append(fn(f"Follow-up: random up-down #{i + 1}", "up_down_net", round(rng.uniform(0.01, 0.95), 3),
                    hidden=True, **F))
    for i, (n, mu, sd) in enumerate([(24, 0.01, 0.05), (252, 0.0005, 0.02), (12, 0.05, 0.3)]):
        t.append(fn(f"Follow-up: random geometric mean #{i + 1}", "geometric_mean_return", _series(rng, n, mu, sd),
                    hidden=True, **F))
    for i in range(2):
        t.append(fn(f"Follow-up: random estimate #{i + 1}", "drag_estimate", round(rng.uniform(-0.02, 0.05), 4),
                    round(rng.uniform(0.01, 0.4), 4), hidden=True, **F))
    return t
