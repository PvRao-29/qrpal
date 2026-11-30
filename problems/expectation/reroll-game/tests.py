import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(14)
    t = [
        fn("One roll of a d6", "game_value", 6, 1, expected=3.5, **T),
        fn("Two rolls of a d6", "game_value", 6, 2, expected=4.25, **T),
        fn("Three rolls of a d6", "game_value", 6, 3, expected=14 / 3, **T),
        fn("Four rolls of a d6", "game_value", 6, 4, expected=89 / 18, **T),
        fn("Five rolls of a d6", "game_value", 6, 5, expected=277 / 54, **T),
        fn("Two rolls of a d20", "game_value", 20, 2, expected=13.0, **T),
        fn("One-sided die", "game_value", 1, 7, expected=1.0, **T),
        fn("Follow-up: d6, fee 1", "value_with_fee", 6, 1, expected=4.0, **F),
        fn("Follow-up: d100, fee 1", "value_with_fee", 100, 1, expected=1223 / 14, **F),
        fn("Follow-up: fee too high to re-roll", "value_with_fee", 6, 5, expected=3.5, **F),
        fn("Follow-up: d6, fee 0.5", "value_with_fee", 6, 0.5, expected=4.5, **F),
        fn("Follow-up: one-sided die", "value_with_fee", 1, 1, expected=1.0, **F),
    ]
    for i in range(3):
        t.append(fn(f"Random die and rolls #{i + 1}", "game_value", rng.randint(3, 100), rng.randint(3, 40), hidden=True, **T))
    t.append(fn("Many rolls of a d6", "game_value", 6, 30, hidden=True, **T))
    for i in range(3):
        t.append(fn(f"Random die and fee #{i + 1}", "value_with_fee", rng.randint(3, 200), round(rng.uniform(0.05, 5), 2), hidden=True, **F))
    t.append(fn("Large die, small fee", "value_with_fee", 500, 0.25, hidden=True, **F))
    return t
