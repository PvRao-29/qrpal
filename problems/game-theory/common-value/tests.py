import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
P2 = {"tag": "Part 2", "rtol": 1e-9, "atol": 1e-12}
S = ["naive", "equilibrium"]


def tests():
    rng = random.Random(3608)
    t = [
        fn("Two bidders bid their signal", "equilibrium_bid", 0.6, 2, expected=0.6, **T),
        fn("Four bidders", "equilibrium_bid", 0.8, 4, expected=0.6, **T),
        fn("Zero signal", "equilibrium_bid", 0.0, 7, expected=0.0, **T),
        fn("Many bidders: half the signal", "equilibrium_bid", 1.0, 40, expected=0.525, **T),
    ]
    for i in range(3):
        t.append(fn(f"Random signal #{i + 1}", "equilibrium_bid", round(rng.random(), 4), rng.randint(2, 40), hidden=True, **T))
    t += [
        # n = 2, b(s) = s: profit (x - y)/2 when x > y, mean 1/2 * 1/6
        fn("Part 2: two equilibrium bidders", "expected_profit", 2, "equilibrium", "equilibrium", expected=1 / 12, **P2),
        fn("Part 2: two naive bidders", "expected_profit", 2, "naive", "naive", expected=1 / 24, **P2),
        fn("Part 2: five naive bidders", "expected_profit", 5, "naive", "naive", **P2),
        fn("Part 2: naive against equilibrium bidders", "expected_profit", 5, "naive", "equilibrium", **P2),
        fn("Part 2: equilibrium against naive bidders", "expected_profit", 5, "equilibrium", "naive", **P2),
        # in equilibrium the winner earns (X(1) - X(2)) / n on average: 1 / (n (n + 1)) in all, 1 / (n^2 (n + 1)) each
        fn("Part 2: ten equilibrium bidders", "expected_profit", 10, "equilibrium", "equilibrium", expected=1 / 1100, **P2),
        fn("Part 2: two bidders, mixed", "expected_profit", 2, "equilibrium", "naive", **P2),
    ]
    for i in range(6):
        t.append(fn(f"Part 2: random auction #{i + 1}", "expected_profit", rng.randint(2, 40), S[i % 2], S[(i // 2) % 2],
                    hidden=True, **P2))
    return t
