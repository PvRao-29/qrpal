import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(21)
    t = [
        fn("One noodle", "expected_loops", 1, expected=1.0, **T),
        fn("Two noodles", "expected_loops", 2, expected=4 / 3, **T),
        fn("Three noodles", "expected_loops", 3, expected=23 / 15, **T),
        fn("Five noodles", "expected_loops", 5, expected=563 / 315, **T),
        fn("A hundred noodles", "expected_loops", 100, **T),
        fn("Follow-up: one of each", "expected_mixed_adjacent", 1, 1, expected=1.0, tag="Follow-up", **T),
        fn("Follow-up: ten boys, ten girls", "expected_mixed_adjacent", 10, 10, expected=10.0, tag="Follow-up", **T),
        fn("Follow-up: three boys, five girls", "expected_mixed_adjacent", 3, 5, expected=3.75, tag="Follow-up", **T),
        fn("Follow-up: no girls", "expected_mixed_adjacent", 3, 0, expected=0.0, tag="Follow-up", **T),
        fn("Follow-up: empty line", "expected_mixed_adjacent", 0, 0, expected=0.0, tag="Follow-up", **T),
    ]
    for i in range(4):
        t.append(fn(f"Random bowl #{i + 1}", "expected_loops", rng.randint(4, 3000), hidden=True, **T))
    t.append(fn("Big bowl", "expected_loops", 100000, hidden=True, **T))
    for i in range(4):
        t.append(fn(f"Random line #{i + 1}", "expected_mixed_adjacent", rng.randint(1, 400), rng.randint(1, 400), tag="Follow-up", hidden=True, **T))
    t.append(fn("One girl among many boys", "expected_mixed_adjacent", 999, 1, expected=1.998, tag="Follow-up", hidden=True, **T))
    return t
