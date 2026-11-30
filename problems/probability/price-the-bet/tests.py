import random
from engine.spec import fn

T = {"rtol": 1e-9}


def _random_bet(rng):
    """A bet whose threshold sits within a few standard deviations of the mean, so the price is not ~0."""
    n = rng.randint(20, 1000)
    p = round(rng.uniform(0.15, 0.85), 3)
    sd = (n * p * (1 - p)) ** 0.5
    k = min(n, max(1, round(n * p + rng.uniform(-1.5, 2.5) * sd)))
    return n, k, round(rng.uniform(1, 500), 2), p


def tests():
    rng = random.Random(10)
    t = [
        fn("At least 60 heads in 100 fair flips pays 10", "fair_price", 100, 60, 10, 0.5, expected=0.28443966820490396, **T),
        fn("At least two heads in three", "fair_price", 3, 2, 8, 0.5, expected=4.0, **T),
        fn("All five heads", "fair_price", 5, 5, 32, 0.5, expected=1.0, **T),
        fn("At least one head, biased coin", "fair_price", 4, 1, 1, 0.1, expected=0.3439, **T),
        fn("k = 0 always pays", "fair_price", 10, 0, 5, 0.3, expected=5.0, **T),
        fn("k > n never pays", "fair_price", 10, 11, 5, 0.3, expected=0.0, **T),
        fn("p = 1", "fair_price", 10, 10, 2.5, 1.0, expected=2.5, **T),
        fn("15 of 20 at p = 0.6", "fair_price", 20, 15, 100, 0.6, **T),
        fn("Follow-up: 60 of 100, normal approximation", "normal_approx_price", 100, 60, 10, 0.5, expected=0.28716559816001795, tag="Follow-up", **T),
        fn("Follow-up: z = 0 gives half the payout", "normal_approx_price", 9, 5, 2, 0.5, expected=1.0, tag="Follow-up", **T),
        fn("Follow-up: 50 of 100", "normal_approx_price", 100, 50, 1, 0.5, expected=0.539827837277029, tag="Follow-up", **T),
        fn("Follow-up: skewed coin, small n", "normal_approx_price", 30, 3, 1, 0.2, tag="Follow-up", **T),
    ]
    for i in range(4):
        t.append(fn(f"Random bet #{i + 1}", "fair_price", *_random_bet(rng), hidden=True, **T))
    t.append(fn("1000 flips", "fair_price", 1000, 520, 50, 0.5, hidden=True, **T))
    for i in range(3):
        t.append(fn(f"Follow-up: random bet #{i + 1}", "normal_approx_price", *_random_bet(rng), tag="Follow-up", hidden=True, **T))
    return t
