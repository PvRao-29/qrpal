import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(74)
    t = [
        fn("Limit 4, d6", "bust_game_value", 4, 6, expected=7 / 4, **T),
        fn("Limit 6, d6", "bust_game_value", 6, 6, expected=49 / 12, **T),
        fn("Limit 10, d6", "bust_game_value", 10, 6, expected=40817 / 5832, **T),
        fn("Limit 12, d6", "bust_game_value", 12, 6, expected=7695859 / 839808, **T),
        fn("Limit 20, d6", "bust_game_value", 20, 6, expected=2611098542647 / 156728328192, **T),
        fn("Limit 1: one face survives", "bust_game_value", 1, 6, expected=1 / 6, **T),
        fn("One-sided die", "bust_game_value", 3, 1, expected=3.0, **T),
        fn("Follow-up: limit 4, d6", "stick_threshold", 4, 6, expected=2, **F),
        fn("Follow-up: limit 10, d6", "stick_threshold", 10, 6, expected=6, **F),
        fn("Follow-up: a tie at limit 5", "stick_threshold", 5, 6, expected=2, **F),
        fn("Follow-up: a tie at limit 20", "stick_threshold", 20, 6, expected=15, **F),
        fn("Follow-up: one-sided die never busts", "stick_threshold", 3, 1, expected=3, **F),
    ]
    # limits small enough (below s(s-1)/2) that "stop as soon as a bust is possible" is not the answer
    for i in range(3):
        s = rng.randint(8, 40)
        t.append(fn(f"Random limit and die #{i + 1}", "bust_game_value", rng.randint(s // 2, s * (s - 1) // 2), s, hidden=True, **T))
    t.append(fn("Large limit", "bust_game_value", 2000, 50, hidden=True, **T))
    for i in range(3):
        s = rng.randint(8, 40)
        t.append(fn(f"Random threshold #{i + 1}", "stick_threshold", rng.randint(s // 2, s * (s - 1) // 2), s, hidden=True, **F))
    t.append(fn("Large limit threshold", "stick_threshold", 3000, 12, hidden=True, **F))
    return t
