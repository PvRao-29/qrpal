import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(63)
    t = [
        fn("Three-sided dice: no points at all", "craps_win_prob", 3, expected=5 / 9, **T),
        fn("Four-sided dice", "craps_win_prob", 4, expected=15 / 28, **T),
        fn("Five-sided dice", "craps_win_prob", 5, expected=461 / 900, **T),
        fn("Casino craps", "craps_win_prob", 6, expected=244 / 495, **T),
        fn("Ten-sided dice", "craps_win_prob", 10, expected=23758489 / 52907400, **T),
        fn("Twenty-sided dice", "craps_win_prob", 20, **T),
        fn("Follow-up: point of 4 on d6", "point_win_prob", 6, 4, expected=1 / 3, **F),
        fn("Follow-up: point of 5 on d6", "point_win_prob", 6, 5, expected=0.4, **F),
        fn("Follow-up: point of 8 on d6", "point_win_prob", 6, 8, expected=5 / 11, **F),
        fn("Follow-up: point of 10 on d6", "point_win_prob", 6, 10, expected=1 / 3, **F),
        fn("Follow-up: point of 4 on d4", "point_win_prob", 4, 4, expected=3 / 7, **F),
        fn("Follow-up: highest point on d10", "point_win_prob", 10, 18, expected=3 / 13, **F),
    ]
    for i in range(4):
        t.append(fn(f"Random dice #{i + 1}", "craps_win_prob", rng.randint(7, 300), hidden=True, **T))
    t.append(fn("Very large dice", "craps_win_prob", 20000, hidden=True, **T))
    for i in range(3):
        n = rng.randint(7, 300)
        pt = rng.choice([k for k in range(4, 2 * n - 1) if k != n + 1])
        t.append(fn(f"Random point #{i + 1}", "point_win_prob", n, pt, hidden=True, **F))
    return t
