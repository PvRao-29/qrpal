import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(35)
    t = [
        fn("Multiple of 4 with a d6", "expected_rolls_until_divisible", 4, 6, expected=4.0, **T),
        fn("Multiple of 5 with a d6", "expected_rolls_until_divisible", 5, 6, expected=5.0, **T),
        fn("Multiple of 10 with a three-sided die", "expected_rolls_until_divisible", 10, 3, expected=10.0, **T),
        fn("Every sum is a multiple of 1", "expected_rolls_until_divisible", 1, 6, expected=1.0, **T),
        fn("One-sided die: the sum just counts rolls", "expected_rolls_until_divisible", 7, 1, expected=7.0, **T),
        fn("Follow-up: d6, n = 4, residue 1", "expected_from_residue", 4, 6, 1, expected=98 / 25, **F),
        fn("Follow-up: d6, n = 4, residue 2", "expected_from_residue", 4, 6, 2, expected=84 / 25, **F),
        fn("Follow-up: d6, n = 4, residue 3", "expected_from_residue", 4, 6, 3, expected=86 / 25, **F),
        fn("Follow-up: d6, n = 5, residue 1", "expected_from_residue", 5, 6, 1, expected=1554 / 311, **F),
        fn("Follow-up: d6, n = 5, residue 4", "expected_from_residue", 5, 6, 4, expected=1296 / 311, **F),
        fn("Follow-up: sides a multiple of n", "expected_from_residue", 3, 6, 2, expected=3.0, **F),
        fn("Follow-up: one-sided die", "expected_from_residue", 7, 1, 3, expected=4.0, **F),
        fn("Multiple of 13 with a d6", "expected_rolls_until_divisible", 13, 6, expected=13.0, hidden=True, **T),
        fn("Multiple of 60 with a d7", "expected_rolls_until_divisible", 60, 7, expected=60.0, hidden=True, **T),
        fn("d6, n = 5, residue 2", "expected_from_residue", 5, 6, 2, expected=1548 / 311, hidden=True, **F),
        fn("d6, n = 5, residue 3", "expected_from_residue", 5, 6, 3, expected=1512 / 311, hidden=True, **F),
    ]
    for k in range(4):
        n = rng.randint(7, 60)
        t.append(fn(f"Random n, sides and residue #{k + 1}", "expected_from_residue", n, rng.randint(2, 30),
                    rng.randint(1, n - 1), hidden=True, **F))
    return t
