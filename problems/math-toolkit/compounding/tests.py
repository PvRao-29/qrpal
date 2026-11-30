import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(103)
    t = [
        fn("Compounded once", "effective_rate", 0.12, 1, expected=0.12, **T),
        fn("Twice a year at 10%", "effective_rate", 0.10, 2, expected=0.1025, **T),
        fn("Monthly at 12%", "effective_rate", 0.12, 12, expected=1.01 ** 12 - 1, **T),
        fn("100% compounded twice", "effective_rate", 1.0, 2, expected=1.25, **T),
        fn("Daily at 5%", "effective_rate", 0.05, 365, **T),
        fn("A negative rate, quarterly", "effective_rate", -0.08, 4, expected=0.98 ** 4 - 1, **T),
        fn("Continuous at 100%", "continuous_rate", 1.0, expected=math.e - 1, **T),
        fn("Continuous at 12%", "continuous_rate", 0.12, expected=0.12749685157937568, **T),
        fn("Doubling at 7%", "doubling_time", 0.07, expected=9.902102579427789, **T),
        fn("Doubling at ln 2", "doubling_time", math.log(2), expected=1.0, **T),
        fn("Zero rate never doubles", "doubling_time", 0.0, expected=None),
        fn("Negative rate never doubles", "doubling_time", -0.03, expected=None),
    ]
    for i in range(3):
        t.append(fn(f"Random effective rate #{i + 1}", "effective_rate", round(rng.uniform(0.01, 0.6), 4),
                    rng.choice([2, 4, 12, 52, 365]), hidden=True, **T))
    t.append(fn("Hourly compounding", "effective_rate", 0.2, 8760, hidden=True, **T))
    t.append(fn("Random continuous rate", "continuous_rate", round(rng.uniform(0.01, 0.6), 4), hidden=True, **T))
    t.append(fn("Random doubling time", "doubling_time", round(rng.uniform(0.005, 0.5), 4), hidden=True, **T))

    t += [
        fn("Follow-up: log return of 10%", "log_return", 0.1, expected=0.09531017980432487, **T, **F),
        fn("Follow-up: log return of a loss", "log_return", -0.5, expected=-math.log(2), **T, **F),
        fn("Follow-up: log return of nothing", "log_return", 0.0, expected=0.0, **T, **F),
        fn("Follow-up: 10% twice", "total_simple_return", [0.1, 0.1], expected=0.21, **T, **F),
        fn("Follow-up: up half, down half", "total_simple_return", [0.5, -0.5], expected=-0.25, **T, **F),
        fn("Follow-up: no returns", "total_simple_return", [], expected=0.0, **T, **F),
        fn("Follow-up: up 10%, down 10%", "up_then_down", 0.1, expected=-0.01, **T, **F),
        fn("Follow-up: up 100%, down 100%", "up_then_down", 1.0, expected=-1.0, **T, **F),
        fn("Follow-up: no move", "up_then_down", 0.0, expected=0.0, **T, **F),
    ]
    t.append(fn("Follow-up: random log return", "log_return", round(rng.uniform(-0.6, 0.9), 4), hidden=True, **T, **F))
    for i in range(2):
        rs = [round(rng.uniform(-0.15, 0.2), 4) for _ in range(rng.randint(3, 30))]
        t.append(fn(f"Follow-up: random return path #{i + 1}", "total_simple_return", rs, hidden=True, **T, **F))
    t.append(fn("Follow-up: random up then down", "up_then_down", round(rng.uniform(0.02, 0.9), 3), hidden=True, **T, **F))
    return t
