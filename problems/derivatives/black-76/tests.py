import math
import random
from engine.spec import fn

P = {"rtol": 1e-9, "atol": 1e-13}
G = {"rtol": 1e-8, "atol": 1e-12}
F_ = {"tag": "Follow-up"}
P2 = {"tag": "Part 2"}


def tests():
    rng = random.Random(707)
    t = [
        # the classic futures put: 20 / 20, 9%, four months, 25% vol -> 1.12
        fn("Textbook futures put", "black76", 20, 20, 4 / 12, 0.09, 0.25, "put", expected=1.12, rtol=3e-3),
        fn("Textbook futures put, exactly", "black76", 20, 20, 4 / 12, 0.09, 0.25, "put", **P),
        # F = K, r = 0: 100 (2 Phi(0.1) - 1)
        fn("At the money, zero rate", "black76", 100, 100, 1, 0, 0.2, "call", expected=100 * (2 * 0.539827837277029 - 1), **P),
        fn("Equals Black-Scholes with q = r (call)", "black76", 100 * math.exp(0.03 * 2), 95, 2, 0.05, 0.3, "call", **P),
        fn("Far out of the money call", "black76", 60, 150, 0.5, 0.04, 0.2, "call", **P),
        fn("Far out of the money put", "black76", 60, 15, 3, 0.02, 0.35, "put", **P),
        fn("Negative rate", "black76", 1.1, 1.0, 1.5, -0.01, 0.1, "put", **P),
    ]
    for i in range(3):
        F = round(rng.uniform(5, 500), 3)
        t.append(fn(f"Random Black-76 #{i + 1}", "black76", F, round(F * math.exp(rng.uniform(-0.6, 0.6)), 3),
                    round(rng.uniform(0.02, 5), 3), round(rng.uniform(-0.01, 0.08), 4), round(rng.uniform(0.05, 0.8), 3),
                    rng.choice(["call", "put"]), hidden=True, **P))
    t += [
        fn("Part 2: Greeks at the money", "black76_greeks", 100, 100, 1, 0, 0.2, "call", **P2, **G),
        fn("Part 2: put Greeks with discounting", "black76_greeks", 80, 90, 0.75, 0.05, 0.3, "put", **P2, **G),
        fn("Part 2: short-dated call", "black76_greeks", 2500, 2550, 7 / 365, 0.04, 0.18, "call", **P2, **G),
    ]
    for i in range(2):
        F = round(rng.uniform(5, 500), 3)
        t.append(fn(f"Part 2: random Greeks #{i + 1}", "black76_greeks", F, round(F * math.exp(rng.uniform(-0.4, 0.4)), 3),
                    round(rng.uniform(0.05, 3), 3), round(rng.uniform(0, 0.08), 4), round(rng.uniform(0.1, 0.6), 3),
                    rng.choice(["call", "put"]), hidden=True, **P2, **G))
    t += [
        fn("Follow-up: Bachelier at the money", "bachelier", 100, 100, 1, 0, 10, "call",
           expected=10 / math.sqrt(2 * math.pi), **F_, **P),
        fn("Follow-up: negative forward, put", "bachelier", -0.5, 0.25, 2, 0.01, 0.8, "put", **F_, **P),
        fn("Follow-up: a rate cap struck at 3%", "bachelier", 0.025, 0.03, 1, 0.025, 0.008, "call", **F_, **P),
        fn("Follow-up: far wing", "bachelier", 0.0, 2.0, 0.5, 0.0, 0.1, "call", **F_, **P),
    ]
    for i in range(3):
        s = rng.uniform(0.05, 5)
        F = round(rng.uniform(-5, 5), 3)
        t.append(fn(f"Follow-up: random Bachelier #{i + 1}", "bachelier", F, round(F + rng.uniform(-3, 3) * s, 3), 1.0,
                    round(rng.uniform(0, 0.06), 4), round(s, 4), rng.choice(["call", "put"]), hidden=True, **F_, **P))
    return t
