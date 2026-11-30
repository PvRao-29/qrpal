import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(41)
    t = [
        fn("1000 coins, one rigged, ten heads", "posterior_double_headed", 1000, 1, 10, expected=1024 / 2023, **T),
        fn("Five coins, one rigged, five heads", "posterior_double_headed", 5, 1, 5, expected=8 / 9, **T),
        fn("Nine heads instead of ten", "posterior_double_headed", 1000, 1, 9, expected=512 / 1511, **T),
        fn("Several rigged coins", "posterior_double_headed", 20, 4, 3, expected=2 / 3, **T),
        fn("No flips: just the prior", "posterior_double_headed", 50, 3, 0, expected=0.06, **T),
        fn("No rigged coin in the bag", "posterior_double_headed", 10, 0, 4, expected=0.0, **T),
        fn("Every coin is rigged", "posterior_double_headed", 7, 7, 3, expected=1.0, **T),
        fn("Follow-up: 1000 coins, ten heads", "prob_next_heads", 1000, 1, 10, expected=3047 / 4046, tag="Follow-up", **T),
        fn("Follow-up: five coins, five heads", "prob_next_heads", 5, 1, 5, expected=17 / 18, tag="Follow-up", **T),
        fn("Follow-up: no flips yet", "prob_next_heads", 50, 3, 0, expected=0.53, tag="Follow-up", **T),
        fn("Follow-up: no rigged coin", "prob_next_heads", 10, 0, 4, expected=0.5, tag="Follow-up", **T),
    ]
    for i in range(4):
        n = rng.randint(2, 5000)
        t.append(fn(f"Random bag #{i + 1}", "posterior_double_headed", n, rng.randint(1, max(1, n // 50)), rng.randint(1, 16), hidden=True, **T))
    t.append(fn("A million coins, twenty heads", "posterior_double_headed", 1000000, 1, 20, hidden=True, **T))
    for i in range(3):
        n = rng.randint(2, 5000)
        t.append(fn(f"Follow-up: random bag #{i + 1}", "prob_next_heads", n, rng.randint(1, max(1, n // 50)), rng.randint(1, 16), tag="Follow-up", hidden=True, **T))
    return t
