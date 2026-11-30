import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-10}
P2 = {"tag": "Part 2"}
F = {"tag": "Follow-up"}


def _args(rng):
    return [round(rng.uniform(0.05, 4), 3), round(rng.uniform(-0.01, 0.08), 4), round(rng.uniform(-0.01, 0.06), 4),
            round(rng.uniform(0, 0.04), 4), round(rng.uniform(0.1, 0.5), 3), round(rng.uniform(0.05, 0.3), 3),
            round(rng.uniform(-0.8, 0.8), 3)]


def tests():
    rng = random.Random(1919)
    t = [
        fn("No rates, no correlation", "quanto_forward", 100, 1, 0.0, 0.0, 0.2, 0.1, 0.0, expected=100.0, **T),
        fn("Positive correlation lowers the forward", "quanto_forward", 100, 1, 0.01, 0.02, 0.2, 0.1, 0.5,
           expected=100 * math.exp(-0.01 - 0.01), **T),
        fn("Negative correlation raises it", "quanto_forward", 3000, 2, 0.001, 0.02, 0.25, 0.12, -0.4, **T),
    ]
    a = _args(rng)
    t.append(fn("Random forward", "quanto_forward", 250.0, a[0], a[2], a[3], a[4], a[5], a[6], hidden=True, **T))
    t += [
        fn("Part 2: no correlation, zero rates: Black's ATM call", "quanto_call", 100, 100, 1, 0.0, 0.0, 0.0, 0.2, 0.1, 0.0,
           expected=100 * (2 * 0.539827837277029 - 1), **P2, **T),
        fn("Part 2: an index quanto", "quanto_call", 3000, 3100, 0.5, 0.05, 0.001, 0.02, 0.25, 0.12, -0.4, **P2, **T),
        fn("Part 2: strong positive correlation", "quanto_call", 50, 45, 2, 0.03, 0.06, 0.0, 0.4, 0.3, 0.9, **P2, **T),
        fn("Part 2: out of the money, short dated", "quanto_call", 100, 125, 0.1, 0.02, 0.0, 0.01, 0.3, 0.15, 0.2, **P2, **T),
    ]
    for i in range(3):
        a = _args(rng)
        S = round(rng.uniform(20, 5000), 2)
        t.append(fn(f"Part 2: random quanto #{i + 1}", "quanto_call", S, round(S * rng.uniform(0.7, 1.4), 2), *a,
                    hidden=True, **P2, **T))
    t += [
        fn("Follow-up: composite, no correlation", "compo_call", 100, 1.2, 120, 1, 0.03, 0.01, 0.0, 0.2, 0.1, 0.0, **F, **T),
        fn("Follow-up: composite, FX hedges the stock", "compo_call", 3000, 0.0091, 27.0, 0.5, 0.05, 0.001, 0.02, 0.25,
           0.12, -0.8, **F, **T),
        fn("Follow-up: composite, riskless FX", "compo_call", 100, 2.0, 210, 1, 0.04, 0.02, 0.01, 0.3, 0.01, 0.0, **F, **T),
    ]
    for i in range(2):
        a = _args(rng)
        S, X = round(rng.uniform(20, 500), 2), round(rng.uniform(0.01, 5), 4)
        t.append(fn(f"Follow-up: random composite #{i + 1}", "compo_call", S, X, round(S * X * rng.uniform(0.7, 1.4), 3),
                    *a, hidden=True, **F, **T))
    return t
