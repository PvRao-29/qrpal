import math
import random
from engine.spec import fn

P = {"rtol": 1e-9, "atol": 1e-13}
E = {"rtol": 1e-6, "atol": 1e-10}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(808)
    s125 = math.log(1.25)
    t = [
        # u = 1.25, d = 0.8, p = 4/9: (4/9) * 25
        fn("One step by hand", "crr_price", 100, 100, 1, 0, 0, s125, 1, "call", expected=100 / 9, **P),
        # two steps: payoffs 56.25, 0, 0 with p^2 = 16/81
        fn("Two steps by hand", "crr_price", 100, 100, 2, 0, 0, s125, 2, "call", expected=16 / 81 * 56.25, **P),
        fn("A hundred steps", "crr_price", 100, 100, 1, 0.05, 0, 0.2, 100, "call", **P),
        fn("Two thousand steps is close to Black-Scholes", "crr_price", 100, 100, 1, 0.05, 0, 0.2, 2000, "call",
           expected=10.450583572185565, rtol=2e-4),
        fn("Put with dividends", "crr_price", 50, 55, 0.5, 0.03, 0.02, 0.3, 250, "put", **P),
        fn("Too coarse for the drift", "crr_price", 100, 100, 1, 0.2, 0, 0.01, 2, "call", expected=None),
        fn("Negative drift, too coarse", "crr_price", 100, 100, 1, 0.0, 0.2, 0.01, 3, "put", expected=None),
        fn("Error at n = 100 (even)", "crr_error", 100, 100, 1, 0.05, 0, 0.2, 100, "call", **E),
        fn("Error at n = 101 (odd): the sign flips", "crr_error", 100, 100, 1, 0.05, 0, 0.2, 101, "call", **E),
        fn("Error away from the money", "crr_error", 100, 110, 1, 0.05, 0, 0.2, 500, "call", **E),
        fn("Error, deep in the money put", "crr_error", 60, 100, 2, 0.04, 0.0, 0.25, 400, "put", **E),
        fn("Error of an invalid tree", "crr_error", 100, 100, 1, 0.2, 0, 0.01, 2, "call", expected=None),
    ]
    for i in range(4):
        S = round(rng.uniform(20, 200), 2)
        args = [S, round(S * rng.uniform(0.7, 1.4), 2), round(rng.uniform(0.1, 3), 3), round(rng.uniform(0, 0.08), 4),
                round(rng.uniform(0, 0.04), 4), round(rng.uniform(0.1, 0.6), 3), rng.choice([37, 120, 501, 1000]),
                rng.choice(["call", "put"])]
        t.append(fn(f"Random tree #{i + 1}", "crr_price", *args, hidden=True, **P))
        t.append(fn(f"Random error #{i + 1}", "crr_error", *args, hidden=True, **E))
    t += [
        fn("Follow-up: smoothed at the money", "crr_smoothed", 100, 100, 1, 0.05, 0, 0.2, 100, "call", **F, **P),
        fn("Follow-up: smoothed, one and two steps", "crr_smoothed", 100, 100, 1, 0, 0, s125, 1, "call", **F, **P),
        fn("Follow-up: smoothed put", "crr_smoothed", 80, 75, 0.5, 0.02, 0.01, 0.35, 301, "put", **F, **P),
        fn("Follow-up: invalid", "crr_smoothed", 100, 100, 1, 0.2, 0, 0.01, 2, "call", expected=None, **F),
    ]
    for i in range(2):
        S = round(rng.uniform(20, 200), 2)
        t.append(fn(f"Follow-up: random #{i + 1}", "crr_smoothed", S, round(S * rng.uniform(0.8, 1.2), 2),
                    round(rng.uniform(0.1, 2), 3), round(rng.uniform(0, 0.06), 4), 0.0, round(rng.uniform(0.15, 0.4), 3),
                    rng.choice([50, 200, 400]), rng.choice(["call", "put"]), hidden=True, **F, **P))
    return t
