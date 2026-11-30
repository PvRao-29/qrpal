import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(58)
    t = [
        fn("Coin flips, first head wins", "first_player_wins", 0.5, 0.5, expected=2 / 3, **T),
        fn("First six wins", "first_player_wins", 1 / 6, 1 / 6, expected=6 / 11, **T),
        fn("Sum of 6 against sum of 7", "first_player_wins", 5 / 36, 6 / 36, expected=30 / 61, **T),
        fn("A never misses", "first_player_wins", 1.0, 0.3, expected=1.0, **T),
        fn("B never misses", "first_player_wins", 0.25, 1.0, expected=0.25, **T),
        fn("B can never succeed", "first_player_wins", 0.2, 0.0, expected=1.0, **T),
        fn("A can never succeed", "first_player_wins", 0.0, 0.4, expected=0.0, **T),
        fn("Nobody can succeed", "first_player_wins", 0.0, 0.0, expected=0.0, **T),
        fn("Follow-up: coin flips", "staggered_race", 0.5, 0.5, expected=0.6, **F),
        fn("Follow-up: sum of 6 against sum of 7", "staggered_race", 5 / 36, 6 / 36, expected=10355 / 22631, **F),
        fn("Follow-up: first six wins", "staggered_race", 1 / 6, 1 / 6, expected=31 / 61, **F),
        fn("Follow-up: B never misses", "staggered_race", 0.25, 1.0, expected=0.25, **F),
        fn("Follow-up: B can never succeed", "staggered_race", 0.3, 0.0, expected=1.0, **F),
        fn("Follow-up: nobody can succeed", "staggered_race", 0.0, 0.0, expected=0.0, **F),
    ]
    for i in range(3):
        t.append(fn(f"Random p and r #{i + 1}", "first_player_wins", round(rng.uniform(0.02, 0.98), 3), round(rng.uniform(0.02, 0.98), 3), hidden=True, **T))
    for i in range(3):
        t.append(fn(f"Random staggered #{i + 1}", "staggered_race", round(rng.uniform(0.02, 0.98), 3), round(rng.uniform(0.02, 0.98), 3), hidden=True, **F))
    return t
