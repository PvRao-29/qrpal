import random
from engine.spec import fn

P = {"rtol": 1e-9, "atol": 0.0}          # prices: relative only, so tail prices must keep their digits
G = {"rtol": 1e-8, "atol": 1e-12}
F = {"tag": "Follow-up"}
P2 = {"tag": "Part 2"}


def tests():
    rng = random.Random(505)
    t = [
        fn("The textbook call", "bs_price", 100, 100, 1, 0.05, 0, 0.2, "call", expected=10.450583572185565, **P),
        fn("The textbook put", "bs_price", 100, 100, 1, 0.05, 0, 0.2, "put", expected=5.573526022256971, **P),
        fn("Dividend yield", "bs_price", 50, 55, 0.75, 0.03, 0.02, 0.3, "call", **P),
        fn("Deep out of the money call", "bs_price", 100, 250, 0.5, 0.02, 0, 0.2, "call", **P),
        fn("A strike ten times the spot", "bs_price", 100, 1000, 1, 0.0, 0, 0.1, "call", **P),
        fn("Deep out of the money put", "bs_price", 100, 20, 2, 0.04, 0.01, 0.25, "put", **P),
        fn("Deep in the money call", "bs_price", 100, 20, 2, 0.04, 0.01, 0.25, "call", **P),
        fn("One minute to expiry", "bs_price", 100, 100, 1 / 525600, 0.05, 0, 0.2, "call", **P),
        fn("Almost no volatility, in the money forward", "bs_price", 100, 100, 1, 0.05, 0, 1e-4, "call",
           expected=100 - 100 * 2.718281828459045 ** -0.05, **P),
        fn("Thirty years, high vol", "bs_price", 100, 100, 30, 0.03, 0.01, 1.2, "put", **P),
    ]
    for i in range(4):
        S, K = round(rng.uniform(20, 200), 2), round(rng.uniform(10, 300), 2)
        args = [S, K, round(rng.uniform(0.02, 5), 3), round(rng.uniform(-0.01, 0.1), 4), round(rng.uniform(0, 0.05), 4),
                round(rng.uniform(0.05, 0.9), 3), rng.choice(["call", "put"])]
        t.append(fn(f"Random price #{i + 1}", "bs_price", *args, hidden=True, **P))
    t.append(fn("Far tail put, hidden", "bs_price", 100, 40, 0.25, 0.03, 0, 0.15, "put", hidden=True, **P))

    t += [
        fn("Part 2: Greeks of the textbook call", "bs_greeks", 100, 100, 1, 0.05, 0, 0.2, "call",
           expected={"delta": 0.6368306511756191, "gamma": 0.018762017345846895, "vega": 37.52403469169379,
                     "theta": -6.414027546438197, "rho": 53.232481545376345}, **P2, **G),
        fn("Part 2: Greeks of the textbook put", "bs_greeks", 100, 100, 1, 0.05, 0, 0.2, "put", **P2, **G),
        fn("Part 2: dividends, put", "bs_greeks", 80, 90, 0.4, 0.06, 0.03, 0.35, "put", **P2, **G),
        fn("Part 2: deep in the money put, positive theta", "bs_greeks", 50, 100, 1, 0.08, 0, 0.2, "put", **P2, **G),
        fn("Part 2: one week, call", "bs_greeks", 100, 102, 1 / 52, 0.03, 0.01, 0.25, "call", **P2, **G),
    ]
    for i in range(3):
        S, K = round(rng.uniform(20, 200), 2), round(rng.uniform(20, 250), 2)
        args = [S, K, round(rng.uniform(0.05, 4), 3), round(rng.uniform(-0.01, 0.1), 4), round(rng.uniform(0, 0.05), 4),
                round(rng.uniform(0.08, 0.8), 3), rng.choice(["call", "put"])]
        t.append(fn(f"Part 2: random Greeks #{i + 1}", "bs_greeks", *args, hidden=True, **P2, **G))

    t += [
        fn("Follow-up: vanna and volga at the money", "bs_second_order", 100, 100, 1, 0.05, 0, 0.2, **F, **G),
        fn("Follow-up: wing", "bs_second_order", 100, 130, 0.5, 0.02, 0.01, 0.3, **F, **G),
    ]
    for i in range(2):
        t.append(fn(f"Follow-up: random #{i + 1}", "bs_second_order", round(rng.uniform(50, 150), 2),
                    round(rng.uniform(50, 150), 2), round(rng.uniform(0.1, 3), 3), round(rng.uniform(0, 0.08), 4),
                    round(rng.uniform(0, 0.04), 4), round(rng.uniform(0.1, 0.6), 3), hidden=True, **F, **G))
    return t
