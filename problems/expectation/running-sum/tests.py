import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(37)
    t = [
        fn("Reach 1", "expected_rolls_to_reach", 1, 6, expected=1.0, **T),
        fn("Reach 2 with a d6", "expected_rolls_to_reach", 2, 6, expected=7 / 6, **T),
        fn("Reach 7 with a d6", "expected_rolls_to_reach", 7, 6, expected=117649 / 46656, **T),
        fn("Reach 10 with a d6", "expected_rolls_to_reach", 10, 6, expected=33495175 / 10077696, **T),
        fn("Reach 3 with a coin-like die", "expected_rolls_to_reach", 3, 2, expected=2.25, **T),
        fn("One-sided die", "expected_rolls_to_reach", 5, 1, expected=5.0, **T),
        fn("Reach 100 with a d6", "expected_rolls_to_reach", 100, 6, **T),
        fn("Follow-up: hit 1", "prob_sum_hits", 1, 6, expected=1 / 6, **F),
        fn("Follow-up: hit 2", "prob_sum_hits", 2, 6, expected=7 / 36, **F),
        fn("Follow-up: hit 7 with a d6", "prob_sum_hits", 7, 6, expected=70993 / 279936, **F),
        fn("Follow-up: hit 10 with a d6", "prob_sum_hits", 10, 6, expected=17492167 / 60466176, **F),
        fn("Follow-up: hit 3 with a coin-like die", "prob_sum_hits", 3, 2, expected=0.625, **F),
        fn("Follow-up: one-sided die", "prob_sum_hits", 4, 1, expected=1.0, **F),
    ]
    for i in range(2):
        s = rng.randint(3, 40)
        t.append(fn(f"Random short target #{i + 1}", "expected_rolls_to_reach", rng.randint(2, 3 * s), s, hidden=True, **T))
    t.append(fn("Random long target", "expected_rolls_to_reach", rng.randint(500, 3000), rng.randint(3, 40), hidden=True, **T))
    t.append(fn("Target equal to the number of sides", "expected_rolls_to_reach", 20, 20, expected=(21 / 20) ** 19, hidden=True, **T))
    for i in range(2):
        s = rng.randint(3, 40)
        t.append(fn(f"Random near value #{i + 1}", "prob_sum_hits", rng.randint(2, 3 * s), s, hidden=True, **F))
    t.append(fn("Random far value", "prob_sum_hits", rng.randint(500, 3000), rng.randint(3, 40), hidden=True, **F))
    return t
