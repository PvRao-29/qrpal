import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}
B = {"tag": "Follow-up"}


def tests():
    rng = random.Random(68)
    t = [
        fn("Hold at 2: a single roll", "turn_value", 2, expected=10 / 3, **T),
        fn("Hold at 1 is the same rule", "turn_value", 1, expected=10 / 3, **T),
        fn("Hold at 3", "turn_value", 3, expected=23 / 6, **T),
        fn("Hold at 10", "turn_value", 10, expected=26725 / 3888, **T),
        fn("Hold at 20", "turn_value", 20, expected=492303203 / 60466176, **T),
        fn("Hold at 21", "turn_value", 21, expected=492303203 / 60466176, **T),
        fn("Hold at 25", "turn_value", 25, expected=52224371461 / 6530347008, **T),
        fn("Follow-up: an ordinary die", "turn_value_general", 20, 6, 1, expected=492303203 / 60466176, **F),
        fn("Follow-up: three-sided die, the 3 busts", "turn_value_general", 3, 3, 3, expected=37 / 27, **F),
        fn("Follow-up: best hold, three-sided die", "best_hold", 3, 3, expected=3, **B),
        fn("Follow-up: best hold, ordinary Pig", "best_hold", 6, 1, expected=20, **B),
        fn("Follow-up: best hold when a 6 busts", "best_hold", 6, 6, expected=15, **B),
    ]
    for i in range(3):
        t.append(fn(f"Random hold #{i + 1}", "turn_value", rng.randint(4, 60), hidden=True, **T))
    t.append(fn("Hold at 100", "turn_value", 100, hidden=True, **T))
    for i in range(3):
        s = rng.randint(3, 30)
        b = rng.randint(1, s)
        t.append(fn(f"Random die and hold #{i + 1}", "turn_value_general", rng.randint(2, s * (s + 1) // 2 + 10), s, b, hidden=True, **F))
    for i in range(3):
        s = rng.randint(3, 30)
        t.append(fn(f"Random best hold #{i + 1}", "best_hold", s, rng.randint(1, s), hidden=True, **B))
    return t
