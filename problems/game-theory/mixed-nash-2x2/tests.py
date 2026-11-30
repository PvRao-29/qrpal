import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}


def tests():
    rng = random.Random(3602)
    t = [
        fn("Matching pennies", "nash_2x2", [[1, -1], [-1, 1]], [[-1, 1], [1, -1]], expected=[[0.5, 0.5]], **T),
        fn("Battle of the sexes", "nash_2x2", [[2, 0], [0, 1]], [[1, 0], [0, 2]],
           expected=[[0, 0], [2 / 3, 1 / 3], [1, 1]], **T),
        fn("Prisoner's dilemma", "nash_2x2", [[3, 0], [5, 1]], [[3, 5], [0, 1]], expected=[[0, 0]], **T),
        # chicken: row 0 / column 0 = swerve; each swerves with probability 9/10
        fn("Chicken", "nash_2x2", [[0, -1], [1, -10]], [[0, 1], [-1, -10]],
           expected=[[0, 1], [0.9, 0.9], [1, 0]], **T),
        fn("Degenerate: a segment and a point", "nash_2x2", [[1, 0], [1, 2]], [[2, 0], [0, 1]],
           expected=[[0, 0], [1 / 3, 1], [1, 1]], **T),
        fn("Degenerate: the column player never cares", "nash_2x2", [[1, 1], [0, 0]], [[1, 1], [0, 0]],
           expected=[[1, 0], [1, 1]], **T),
        fn("Degenerate: nobody cares", "nash_2x2", [[0, 0], [0, 0]], [[0, 0], [0, 0]],
           expected=[[0, 0], [0, 1], [1, 0], [1, 1]], **T),
        fn("Asymmetric mixing", "nash_2x2", [[3, -2], [-1, 4]], [[-5, 1], [2, -3]], **T),
        fn("Coordination with unequal stakes", "nash_2x2", [[9, 0], [0, 1]], [[9, 0], [0, 1]],
           expected=[[0, 0], [0.1, 0.1], [1, 1]], **T),
    ]
    for i in range(7):
        A = [[rng.randint(-20, 20) for _ in range(2)] for _ in range(2)]
        B = [[rng.randint(-20, 20) for _ in range(2)] for _ in range(2)]
        t.append(fn(f"Random game #{i + 1}", "nash_2x2", A, B, hidden=True, **T))
    for i in range(5):
        A = [[rng.randint(-2, 2) for _ in range(2)] for _ in range(2)]
        B = [[rng.randint(-2, 2) for _ in range(2)] for _ in range(2)]
        t.append(fn(f"Random game with ties #{i + 1}", "nash_2x2", A, B, hidden=True, **T))
    return t
