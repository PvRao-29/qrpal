import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-12}


def tests():
    rng = random.Random(66)
    t = [
        fn("One die", "expected_score", 1, expected=7.0, **T),
        fn("Two dice", "expected_score", 2, expected=56 / 5, **T),
        fn("Three dice", "expected_score", 3, expected=1302 / 95, **T),
        fn("Five dice: the usual game", "expected_score", 5, expected=837242 / 52117, **T),
        fn("Follow-up: the usual game again", "expected_score_general", 5, 6, [2, 5], expected=837242 / 52117, **F),
        fn("Follow-up: one die, only a 6 is dead", "expected_score_general", 1, 6, [6], expected=15.0, **F),
        fn("Follow-up: one die, only a 1 is dead", "expected_score_general", 1, 6, [1], expected=20.0, **F),
        fn("Follow-up: every face is dead", "expected_score_general", 2, 6, [1, 2, 3, 4, 5, 6], expected=0.0, **F),
        fn("Follow-up: two-sided dice, the 2 is dead", "expected_score_general", 2, 2, [2], expected=4 / 3, **F),
        fn("Four dice", "expected_score", 4, expected=3752 / 247, hidden=True, **T),
        fn("Six dice", "expected_score", 6, expected=4319412 / 260585, hidden=True, **T),
        fn("Ten dice", "expected_score", 10, expected=9932935945754444 / 577645434482545, hidden=True, **T),
        fn("Seventeen dice", "expected_score", 17, hidden=True, **T),
        fn("Forty dice", "expected_score", 40, hidden=True, **T),
    ]
    for i in range(4):
        sides = rng.randint(3, 20)
        dead = sorted(rng.sample(range(1, sides + 1), rng.randint(1, max(1, sides // 3))))
        t.append(fn(f"Random dice and dead faces #{i + 1}", "expected_score_general", rng.randint(2, 30), sides, dead, hidden=True, **F))
    t.append(fn("Twenty-sided dice, high faces dead", "expected_score_general", 12, 20, [19, 20], hidden=True, **F))
    return t
