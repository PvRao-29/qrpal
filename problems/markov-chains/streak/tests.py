import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(7)
    t = [
        fn("One six", "expected_trials", 1 / 6, 1, expected=6.0, **T),
        fn("Two sixes in a row", "expected_trials", 1 / 6, 2, expected=42.0, **T),
        fn("HHH with a fair coin", "expected_trials", 0.5, 3, expected=14.0, **T),
        fn("Certain success", "expected_trials", 1.0, 5, expected=5.0, **T),
        fn("Biased coin, streak of 4", "expected_trials", 0.7, 4, **T),
        fn("Rare event, streak of 2", "expected_trials", 0.01, 2, expected=10100.0, **T),
        fn("Follow-up: a repeat on a d6", "expected_rolls_any_face", 6, 2, expected=7.0, tag="Follow-up", **T),
        fn("Follow-up: HHH or TTT", "expected_rolls_any_face", 2, 3, expected=7.0, tag="Follow-up", **T),
        fn("Follow-up: a streak of one is the first roll", "expected_rolls_any_face", 20, 1, expected=1.0, tag="Follow-up", **T),
        fn("Follow-up: one-sided die", "expected_rolls_any_face", 1, 5, expected=5.0, tag="Follow-up", **T),
    ]
    for i in range(5):
        t.append(fn(f"Random p and k #{i + 1}", "expected_trials", round(rng.uniform(0.05, 0.95), 3), rng.randint(1, 12), hidden=True, **T))
    t.append(fn("Long streak", "expected_trials", 0.9, 40, hidden=True, **T))
    for i in range(4):
        t.append(fn(f"Random die #{i + 1}", "expected_rolls_any_face", rng.randint(2, 100), rng.randint(2, 6), tag="Follow-up", hidden=True, **T))
    return t
