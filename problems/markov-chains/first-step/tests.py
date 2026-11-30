import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(55)
    t = [
        fn("A six before an odd number", "prob_before", 1 / 6, 1 / 2, expected=0.25, **T),
        fn("Craps: a 4 before a 7", "prob_before", 3 / 36, 6 / 36, expected=1 / 3, **T),
        fn("B never happens", "prob_before", 0.2, 0.0, expected=1.0, **T),
        fn("Craps: a 6 before a 7", "prob_before", 5 / 36, 6 / 36, expected=5 / 11, hidden=True, **T),
        fn("Random a and b", "prob_before", round(rng.uniform(0.01, 0.5), 3), round(rng.uniform(0.01, 0.5), 3), hidden=True, **T),
        fn("Both faces, fair coin", "expected_until_both", 0.5, expected=3.0, **T),
        fn("Both faces, 90% heads", "expected_until_both", 0.9, expected=91 / 9, **T),
        fn("Both faces, one third heads", "expected_until_both", 1 / 3, expected=3.5, hidden=True, **T),
        fn("Both faces, random coin", "expected_until_both", round(rng.uniform(0.05, 0.95), 3), hidden=True, **T),
        fn("Both faces, very biased coin", "expected_until_both", 0.001, expected=1 + 0.001 / 0.999 + 999, hidden=True, **T),
        fn("Follow-up: one step, forced", "expected_crossing", 1, 0.3, expected=1.0, **F),
        fn("Follow-up: three points, p = 2/3", "expected_crossing", 3, 2 / 3, expected=5.5, **F),
        fn("Follow-up: fair walk to 4", "expected_crossing", 4, 0.5, expected=16.0, **F),
        fn("Follow-up: p = 1 walks straight there", "expected_crossing", 7, 1.0, expected=7.0, **F),
        fn("Follow-up: fair walk to 2000", "expected_crossing", 2000, 0.5, expected=4000000.0, hidden=True, **F),
        fn("Follow-up: against the drift", "expected_crossing", rng.randint(10, 25), round(rng.uniform(0.3, 0.45), 3), hidden=True, **F),
        fn("Follow-up: long path with the drift", "expected_crossing", rng.randint(100, 2000), round(rng.uniform(0.5, 0.95), 3), hidden=True, **F),
        fn("Follow-up: short path, random p", "expected_crossing", rng.randint(2, 12), round(rng.uniform(0.2, 0.9), 3), hidden=True, **F),
    ]
    return t
