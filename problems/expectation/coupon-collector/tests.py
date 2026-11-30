import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}
S = {"tag": "Stretch", "rtol": 1e-9}

TWO_DICE = [(6 - abs(7 - s)) / 36 for s in range(2, 13)]     # P(sum = 2), ..., P(sum = 12)


def _weights(rng, m):
    w = [rng.randint(1, 20) for _ in range(m)]
    return [x / sum(w) for x in w]


def tests():
    rng = random.Random(33)
    t = [
        fn("One face", "expected_rolls_all_faces", 1, expected=1.0, **T),
        fn("A coin", "expected_rolls_all_faces", 2, expected=3.0, **T),
        fn("A six-sided die", "expected_rolls_all_faces", 6, expected=14.7, **T),
        fn("Follow-up: two rolls of a d6", "expected_distinct", 6, 2, expected=11 / 6, **F),
        fn("Follow-up: ten rolls of a d6", "expected_distinct", 6, 10, expected=50700551 / 10077696, **F),
        fn("Follow-up: no rolls", "expected_distinct", 6, 0, expected=0.0, **F),
        fn("Follow-up: one-sided die", "expected_distinct", 1, 5, expected=1.0, **F),
        fn("Stretch: two equal coupons", "expected_draws", [0.5, 0.5], expected=3.0, **S),
        fn("Stretch: one rare coupon", "expected_draws", [0.25, 0.75], expected=13 / 3, **S),
        fn("Stretch: all sums of two dice", "expected_draws", TWO_DICE, expected=769767316159 / 12574325400, **S),
        fn("Stretch: equal probabilities match part 1", "expected_draws", [0.125] * 8, expected=761 / 35, **S),
    ]
    for i in range(3):
        t.append(fn(f"Random die #{i + 1}", "expected_rolls_all_faces", rng.randint(7, 2000), hidden=True, **T))
    for i in range(3):
        t.append(fn(f"Random die and rolls #{i + 1}", "expected_distinct", rng.randint(2, 500), rng.randint(2, 1500), hidden=True, **F))
    for i, m in enumerate((3, 7, 12)):
        t.append(fn(f"Random coupons #{i + 1}", "expected_draws", _weights(rng, m), hidden=True, **S))
    return t
