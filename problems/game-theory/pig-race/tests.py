import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}


def tests():
    rng = random.Random(3614)
    t = [
        fn("Target 1: one good roll", "win_probability", 1, 6, expected=6 / 7, **T),
        fn("Target 2: still one good roll", "win_probability", 2, 6, expected=6 / 7, **T),
        fn("Target 1, a coin-like die", "win_probability", 1, 2, expected=2 / 3, **T),
        fn("Two-sided die to 5", "win_probability", 5, 2, **T),
        fn("Six-sided die to 12", "win_probability", 12, 6, **T),
        fn("Start of the game as a state", "state_win_probability", 1, 6, 0, 0, 0, expected=6 / 7, **T),
        fn("Close to winning, mid-turn", "state_win_probability", 20, 6, 10, 15, 8, **T),
        fn("Far behind", "state_win_probability", 20, 6, 0, 18, 0, **T),
        fn("Eight-sided die to 15", "win_probability", 15, 8, **T),
        # Neller and Presser (2004): with optimal play the first player wins about 53.06% of the time
        fn("The standard game: 100 points, six-sided die", "win_probability", 100, 6, expected=0.5306, rtol=1e-3),
    ]
    for i in range(4):
        target, sides = rng.randint(6, 25), rng.randint(2, 8)
        t.append(fn(f"Random game #{i + 1}", "win_probability", target, sides, hidden=True, **T))
    for i in range(3):
        target, sides = rng.randint(8, 22), rng.randint(3, 7)
        me, opp = rng.randint(0, target - 1), rng.randint(0, target - 1)
        turn = rng.randint(0, target - 1 - me)
        t.append(fn(f"Random state #{i + 1}", "state_win_probability", target, sides, me, opp, turn, hidden=True, **T))
    t.append(fn("Six-sided die to 30", "win_probability", 30, 6, hidden=True, **T))
    return t
