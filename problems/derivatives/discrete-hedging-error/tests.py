import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
S = {"rtol": 1e-9, "atol": 0.0}
P2 = {"tag": "Part 2"}
F = {"tag": "Follow-up"}


def _path(seed, S0, n, Tm, vol):
    rng = random.Random(seed)
    dt = Tm / n
    out = [S0]
    for _ in range(n):
        out.append(round(out[-1] * math.exp(-vol * vol / 2 * dt + vol * math.sqrt(dt) * rng.gauss(0, 1)), 6))
    return out


def tests():
    rng = random.Random(1313)
    e04 = math.exp(0.04)
    t = [
        # V0 = 10^4 e^0.04, delta 200 e^0.04, move +10, payoff 12100
        fn("One step, a 10% move", "hedge_error", [100, 110], 0.2, 1, expected=1e4 * e04 + 200 * e04 * 10 - 12100, **T),
        fn("One step, no move", "hedge_error", [100, 100], 0.2, 1, expected=1e4 * (e04 - 1), **T),
        fn("Ten steps", "hedge_error", _path(1, 100, 10, 1, 0.2), 0.2, 1, **T),
        fn("Daily for a year", "hedge_error", _path(2, 50, 252, 1, 0.3), 0.3, 1, **T),
        fn("A thousand steps, low vol", "hedge_error", _path(3, 1000, 1000, 2, 0.05), 0.05, 2, **T),
        fn("Hidden path", "hedge_error", _path(4, 80, 500, 0.5, 0.6), 0.6, 0.5, hidden=True, **T),
        fn("Part 2: one rebalance", "hedge_error_sd", 100, 0.2, 1, 1, **P2, **S),
        fn("Part 2: a hundred rebalances", "hedge_error_sd", 100, 0.2, 1, 100, **P2, **S),
        fn("Part 2: ten thousand", "hedge_error_sd", 100, 0.2, 1, 10000, **P2, **S),
        fn("Part 2: ten million, low vol", "hedge_error_sd", 100, 0.01, 1, 10 ** 7, **P2, **S),
        fn("Part 2: high vol, long", "hedge_error_sd", 20, 0.9, 5, 50, **P2, **S),
    ]
    for i in range(3):
        t.append(fn(f"Part 2: random #{i + 1}", "hedge_error_sd", round(rng.uniform(1, 5000), 2),
                    round(rng.uniform(0.01, 1), 4), round(rng.uniform(0.01, 5), 3), rng.choice([3, 365, 10 ** 5, 10 ** 6]),
                    hidden=True, **P2, **S))
    t += [
        fn("Follow-up: one step is enough", "steps_needed", 100, 0.2, 1, 1000.0, expected=1, **F),
        fn("Follow-up: just above a hundred", "steps_needed", 100, 0.2, 1, 62.0, **F),
        fn("Follow-up: a low-vol name", "steps_needed", 100, 0.05, 1, 1.0, **F),
        fn("Follow-up: random", "steps_needed", 30, 0.4, 0.5, 5.0, hidden=True, **F),
    ]
    return t
