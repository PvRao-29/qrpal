import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-12}


def tests():
    rng = random.Random(3604)
    t = [
        fn("Truthful bid, two bidders", "bidder_utility", 0.8, 0.8, 2, expected=0.32, **T),
        fn("Shading the bid loses", "bidder_utility", 0.8, 0.6, 2, expected=0.3, **T),
        fn("Overbidding loses", "bidder_utility", 0.8, 1.0, 2, expected=0.3, **T),
        fn("Bid above every possible value", "bidder_utility", 0.5, 3.0, 4, expected=0.5 - 0.75, **T),
        fn("Alone in the auction", "bidder_utility", 0.3, 0.1, 1, expected=0.3, **T),
        fn("Zero bid", "bidder_utility", 0.7, 0.0, 5, expected=0.0, **T),
        fn("Ten bidders", "bidder_utility", 0.9, 0.9, 10, expected=0.9 ** 10 / 10, **T),
        fn("Revenue, two bidders", "expected_revenue", 2, 0.0, expected=1 / 3, **T),
        fn("Revenue with reserve 1/2", "expected_revenue", 2, 0.5, expected=5 / 12, **T),
        fn("Single bidder", "expected_revenue", 1, 0.5, expected=0.25, **T),
        fn("Many bidders, no reserve", "expected_revenue", 99, 0.0, expected=98 / 100, **T),
        fn("Reserve at the top", "expected_revenue", 6, 1.0, expected=0.0, **T),
        fn("Reserve barely matters with many bidders", "expected_revenue", 50, 0.5, **T),
    ]
    for i in range(4):
        t.append(fn(f"Random bid #{i + 1}", "bidder_utility", round(rng.random(), 4), round(rng.uniform(0, 1.3), 4),
                    rng.randint(1, 30), hidden=True, **T))
    for i in range(4):
        t.append(fn(f"Random auction #{i + 1}", "expected_revenue", rng.randint(1, 200), round(rng.random(), 4),
                    hidden=True, **T))
    t += [
        fn("Follow-up: worthless to the seller", "optimal_reserve", 2, 0.0, expected=0.5, **F),
        fn("Follow-up: seller value 0.4", "optimal_reserve", 5, 0.4, expected=0.7, **F),
        fn("Follow-up: one bidder", "optimal_reserve", 1, 0.2, expected=0.6, **F),
    ]
    for i in range(3):
        t.append(fn(f"Follow-up: random seller #{i + 1}", "optimal_reserve", rng.randint(1, 40), round(rng.random(), 4),
                    hidden=True, **F))
    return t
