import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}


def _series(rng, n, mu, sd):
    return [round(rng.gauss(mu, sd), 4) + 0.0 for _ in range(n)]      # + 0.0 turns -0.0 into 0.0


def tests():
    rng = random.Random(11)
    t = [
        # mean 0.01, s^2 = 0.001 / 4  ->  sqrt(12 * 0.0001 / 0.00025) = sqrt(4.8)
        fn("Five monthly returns", "sharpe", [0.02, -0.01, 0.03, 0.0, 0.01], 12, expected=math.sqrt(4.8), **T),
        fn("Three daily returns", "sharpe", [0.01, 0.02, 0.03], 252, expected=2 * math.sqrt(252), **T),
        # mean -0.01, s^2 = 0.0008 / 3  ->  -sqrt(52 * 0.375)
        fn("Losing strategy, weekly", "sharpe", [-0.01, 0.01, -0.03, -0.01], 52, expected=-math.sqrt(19.5), **T),
        fn("Zero mean", "sharpe", [0.01, -0.01, 0.02, -0.02], 252, expected=0.0, **T),
        fn("Constant returns", "sharpe", [0.01, 0.01, 0.01], 252, expected=None),
        fn("Constant returns, watch the round-off", "sharpe", [0.1, 0.1, 0.1], 252, expected=None),
        fn("One return", "sharpe", [0.01], 252, expected=None),
        fn("No returns", "sharpe", [], 12, expected=None),
    ]
    for i, (n, p, mu, sd) in enumerate([(60, 12, 0.008, 0.03), (250, 252, 0.0006, 0.01), (40, 4, -0.01, 0.06)]):
        t.append(fn(f"Random series #{i + 1}", "sharpe", _series(rng, n, mu, sd), p, hidden=True, **T))
    t.append(fn("Twenty years of daily returns", "sharpe", _series(rng, 5040, 0.0004, 0.012), 252, hidden=True, **T))

    t += [
        # active returns 0.02, -0.01, 0.03, 0.0, 0.01: the first example again, quarterly  ->  sqrt(4 * 0.4)
        fn("Follow-up: information ratio", "information_ratio", [0.05, 0.01, 0.02, -0.03, 0.04],
           [0.03, 0.02, -0.01, -0.03, 0.03], 4, expected=math.sqrt(1.6), rtol=1e-9, **F),
        fn("Follow-up: the portfolio is the benchmark", "information_ratio", [0.01, -0.02, 0.03], [0.01, -0.02, 0.03],
           12, expected=None, **F),
        fn("Follow-up: Sharpe 1 at t = 2", "years_needed", 1.0, 2.0, expected=4.0, rtol=1e-9, **F),
        fn("Follow-up: Sharpe 2 at t = 2", "years_needed", 2.0, 2.0, expected=1.0, rtol=1e-9, **F),
        fn("Follow-up: Sharpe 0.5 at t = 3", "years_needed", 0.5, 3.0, expected=36.0, rtol=1e-9, **F),
        fn("Follow-up: no edge", "years_needed", 0.0, 2.0, expected=None, **F),
    ]
    for i, (n, p) in enumerate([(36, 12), (120, 252)]):
        port = _series(rng, n, 0.004, 0.02)
        bench = [round(x - rng.gauss(0.001, 0.006), 4) + 0.0 for x in port]
        t.append(fn(f"Follow-up: random portfolio and benchmark #{i + 1}", "information_ratio", port, bench, p,
                    hidden=True, rtol=1e-9, **F))
    for i in range(2):
        t.append(fn(f"Follow-up: random Sharpe and t #{i + 1}", "years_needed", round(rng.uniform(0.2, 4.0), 3),
                    round(rng.uniform(1.0, 5.0), 3), hidden=True, rtol=1e-9, **F))
    t.append(fn("Follow-up: negative Sharpe", "years_needed", -0.75, 2.0, expected=None, hidden=True, **F))
    return t
