import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(202)
    t = [
        fn("Two fair coins", "prob_all_heads_given_one", 2, expected=1 / 3, **T),
        fn("Three fair coins", "prob_all_heads_given_one", 3, expected=1 / 7, **T),
        fn("A single coin", "prob_all_heads_given_one", 1, expected=1.0, **T),
        fn("Ten fair coins", "prob_all_heads_given_one", 10, expected=1 / 1023, **T),
        fn("p = 1/2 is the fair case", "prob_all_given_at_least_one", 2, 0.5, expected=1 / 3, **T),
        fn("Two coins that land heads 90% of the time", "prob_all_given_at_least_one", 2, 0.9, expected=9 / 11, **T),
        fn("Heads is certain", "prob_all_given_at_least_one", 4, 1.0, expected=1.0, **T),
        fn("Heads is impossible", "prob_all_given_at_least_one", 3, 0.0, expected=None),
        # tiny p: the denominator 1 - (1 - p)^n cancels in floats. Exact value p^2 / (2p - p^2) = p / (2 - p).
        fn("Heads is a one-in-a-billion event", "prob_all_given_at_least_one", 2, 1e-9, expected=5.000000002500001e-10, hidden=True, **T),
        fn("Follow-up: three pancakes", "prob_other_side_a", 1, 1, 1, expected=2 / 3, tag="Follow-up", **T),
        fn("Follow-up: one A/A card and two mixed", "prob_other_side_a", 1, 2, 0, expected=0.5, tag="Follow-up", **T),
        fn("Follow-up: no A/A card", "prob_other_side_a", 0, 3, 2, expected=0.0, tag="Follow-up", **T),
        fn("Follow-up: no A face in the bag", "prob_other_side_a", 0, 0, 4, expected=None, tag="Follow-up"),
    ]
    t.append(fn("Fair coins, hidden n", "prob_all_heads_given_one", rng.randint(5, 20), hidden=True, **T))
    for i in range(3):
        t.append(fn(f"Random n and p #{i + 1}", "prob_all_given_at_least_one", rng.randint(2, 12), round(rng.uniform(0.05, 0.95), 3), hidden=True, **T))
    for i in range(3):
        t.append(fn(f"Follow-up: random bag #{i + 1}", "prob_other_side_a", rng.randint(1, 60), rng.randint(1, 60), rng.randint(0, 60),
                    tag="Follow-up", hidden=True, **T))
    return t
