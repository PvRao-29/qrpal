import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-12}


def tests():
    rng = random.Random(3607)
    t = [
        fn("Two uniform bidders", "equilibrium_bid", 0.6, 2, 1.0, 0.0, expected=0.3, **T),
        fn("Power-law values", "equilibrium_bid", 0.9, 3, 2.0, 0.0, expected=0.72, **T),
        fn("Ten uniform bidders", "equilibrium_bid", 0.5, 10, 1.0, 0.0, expected=0.45, **T),
        # b(1) = 1 - (1 - 1/4) / 2 = 5/8
        fn("Reserve: the top type", "equilibrium_bid", 1.0, 2, 1.0, 0.5, expected=0.625, **T),
        fn("Reserve: the marginal type bids the reserve", "equilibrium_bid", 0.5, 4, 1.5, 0.5, expected=0.5, **T),
        fn("Below the reserve", "equilibrium_bid", 0.4, 2, 1.0, 0.5, expected=None, **T),
        fn("A single bidder pays the reserve", "equilibrium_bid", 0.8, 1, 1.0, 0.3, expected=0.3, **T),
        fn("Zero value", "equilibrium_bid", 0.0, 3, 1.0, 0.0, expected=0.0, **T),
        fn("Values bunched near zero (a < 1)", "equilibrium_bid", 0.7, 5, 0.25, 0.2, **T),
        fn("Revenue, three uniform bidders", "expected_revenue", 3, 1.0, 0.0, "first", expected=0.5, **T),
        fn("Revenue equivalence, second price", "expected_revenue", 3, 1.0, 0.0, "second", expected=0.5, **T),
        fn("Second price with reserve 1/2", "expected_revenue", 2, 1.0, 0.5, "second", expected=5 / 12, **T),
        fn("First price with reserve 1/2", "expected_revenue", 2, 1.0, 0.5, "first", expected=5 / 12, **T),
        fn("One bidder, posted price", "expected_revenue", 1, 2.0, 0.6, "first", expected=0.6 * (1 - 0.36), **T),
    ]
    for i in range(5):
        n, a, r = rng.randint(1, 20), round(rng.uniform(0.25, 5), 3), rng.choice([0.0, round(rng.uniform(0, 0.9), 3)])
        t.append(fn(f"Random bid #{i + 1}", "equilibrium_bid", round(rng.uniform(r, 1), 4), n, a, r, hidden=True, **T))
    for i in range(6):
        n, a, r = rng.randint(1, 20), round(rng.uniform(0.25, 5), 3), rng.choice([0.0, round(rng.uniform(0, 0.9), 3)])
        t.append(fn(f"Random auction #{i + 1}", "expected_revenue", n, a, r, ["first", "second"][i % 2], hidden=True, **T))
    t += [
        fn("Follow-up: two uniform bidders", "interim_utility", 0.6, 2, 1.0, 0.0, expected=0.18, **F),
        fn("Follow-up: below the reserve", "interim_utility", 0.2, 3, 1.0, 0.5, expected=0.0, **F),
        fn("Follow-up: power law with reserve", "interim_utility", 0.9, 4, 0.5, 0.3, **F),
    ]
    for i in range(3):
        n, a, r = rng.randint(1, 20), round(rng.uniform(0.25, 5), 3), rng.choice([0.0, round(rng.uniform(0, 0.9), 3)])
        t.append(fn(f"Follow-up: random bidder #{i + 1}", "interim_utility", round(rng.uniform(r, 1), 4), n, a, r, hidden=True, **F))
    return t
