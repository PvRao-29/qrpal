import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-9}


def tests():
    rng = random.Random(96)
    t = [
        fn("Classic case: every bid loses", "expected_profit", 0, 1, 1.5, 0.6, expected=-0.09, **T),
        fn("Bidding above the whole range", "expected_profit", 0, 1, 1.5, 1.2, expected=-0.45, **T),
        fn("A floor under the value", "expected_profit", 1, 3, 1.5, 2.0, expected=0.125, **T),
        fn("A bid below the floor is never accepted", "expected_profit", 1, 3, 1.5, 0.5, expected=0.0, **T),
        fn("Multiplier 2 from zero breaks even", "expected_profit", 0, 1, 2, 0.7, expected=0.0, **T),
    ]
    for i in range(4):
        lo = rng.choice([0, round(rng.uniform(0.5, 20), 2)])
        hi = round(lo + rng.uniform(1, 30), 2)
        bid = round(hi + rng.uniform(0.5, 5), 2) if i == 3 else round(rng.uniform(lo, hi), 2)     # the last one overbids
        t.append(fn(f"Random bid #{i + 1}", "expected_profit", lo, hi, round(rng.uniform(0.5, 3), 2), bid, hidden=True, **T))
    t += [
        fn("Classic case: bid nothing", "optimal_bid", 0, 1, 1.5, expected=0, **F),
        fn("Big synergy: bid the top", "optimal_bid", 0, 1, 2.5, expected=1, **F),
        fn("Knife-edge: every bid ties, return the smallest", "optimal_bid", 0, 1, 2, expected=0, **F),
        fn("A floor makes the optimum interior", "optimal_bid", 1, 3, 1.5, expected=2.0, **F),
        fn("Interior optimum capped at hi", "optimal_bid", 1, 1.5, 1.5, expected=1.5, **F),
        fn("Worth less to you than to the owner", "optimal_bid", 1, 3, 0.8, expected=1, **F),
    ]
    # hidden: one from each regime, with a floor
    for i, m in enumerate([round(rng.uniform(1.05, 1.45), 2), round(rng.uniform(1.5, 1.95), 2), round(rng.uniform(2.05, 3), 2),
                           round(rng.uniform(0.2, 0.95), 2)]):
        lo = round(rng.uniform(2, 20), 2)
        hi = round(lo * (rng.uniform(2.5, 6) if i == 0 else rng.uniform(1.2, 2.5)), 2)
        t.append(fn(f"Random company #{i + 1}", "optimal_bid", lo, hi, m, hidden=True, **F))
    t.append(fn("Random company #5", "optimal_bid", 0, round(rng.uniform(1, 50), 2), round(rng.uniform(1.1, 1.9), 2), hidden=True, **F))
    return t
