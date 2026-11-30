import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(13)
    t = [
        fn("Max of two d6", "expected_max", 6, 2, expected=161 / 36, **T),
        fn("Min of two d6", "expected_min", 6, 2, expected=91 / 36, **T),
        fn("One die", "expected_max", 6, 1, expected=3.5, **T),
        fn("Max of three d6", "expected_max", 6, 3, expected=119 / 24, **T),
        fn("d20 with advantage", "expected_max", 20, 2, expected=13.825, **T),
        fn("d20 with disadvantage", "expected_min", 20, 2, expected=7.175, **T),
        fn("One-sided die", "expected_min", 1, 5, expected=1.0, **T),
        fn("Follow-up: largest of 4 uniforms", "expected_order_stat", 4, 4, expected=0.8, tag="Follow-up", **T),
        fn("Follow-up: smaller of 2 uniforms", "expected_order_stat", 2, 1, expected=1 / 3, tag="Follow-up", **T),
        fn("Follow-up: median of 5 uniforms", "expected_order_stat", 5, 3, expected=0.5, tag="Follow-up", **T),
        fn("Follow-up: P(max of two d6 is 6)", "prob_max_equals", 6, 2, 6, expected=11 / 36, tag="Follow-up", **T),
        fn("Follow-up: P(max of seven d6 is 3)", "prob_max_equals", 6, 7, 3, expected=2059 / 279936, tag="Follow-up", **T),
    ]
    for i in range(2):
        t.append(fn(f"Random max #{i + 1}", "expected_max", rng.randint(3, 120), rng.randint(2, 12), hidden=True, **T))
    for i in range(2):
        t.append(fn(f"Random min #{i + 1}", "expected_min", rng.randint(3, 120), rng.randint(2, 12), hidden=True, **T))
    for i in range(2):
        n = rng.randint(3, 500)
        t.append(fn(f"Follow-up: random order statistic #{i + 1}", "expected_order_stat", n, rng.randint(1, n - 1), tag="Follow-up", hidden=True, **T))
    for i in range(2):
        s = rng.randint(4, 60)
        t.append(fn(f"Follow-up: random max value #{i + 1}", "prob_max_equals", s, rng.randint(2, 8), rng.randint(s // 2, s), tag="Follow-up", hidden=True, **T))
    return t
