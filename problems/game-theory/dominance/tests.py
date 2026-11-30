import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def _game(rng, m, n, lo=-9, hi=9):
    return ([[rng.randint(lo, hi) for _ in range(n)] for _ in range(m)],
            [[rng.randint(lo, hi) for _ in range(n)] for _ in range(m)])


def tests():
    rng = random.Random(3601)
    t = [
        fn("Prisoner's dilemma", "iterated_dominance", [[3, 0], [5, 1]], [[3, 5], [0, 1]], expected=[[1], [1]]),
        fn("Two rounds of removal", "iterated_dominance", [[1, 1, 0], [0, 0, 2]], [[0, 2, 1], [3, 1, 0]],
           expected=[[0], [1]]),
        fn("Matching pennies: nothing goes", "iterated_dominance", [[1, -1], [-1, 1]], [[-1, 1], [1, -1]],
           expected=[[0, 1], [0, 1]]),
        fn("Weak dominance is not enough", "iterated_dominance", [[1, 1], [1, 0]], [[2, 2], [2, 2]],
           expected=[[0, 1], [0, 1]]),
        fn("Identical rows survive together", "iterated_dominance", [[2, 3], [2, 3], [1, 2]], [[0, 1], [0, 1], [0, 1]],
           expected=[[0, 1], [1]]),
        fn("One-by-one game", "iterated_dominance", [[7]], [[-3]], expected=[[0], [0]]),
        # A chain: each removal unlocks the next one, alternating between the players
        fn("A long chain", "iterated_dominance",
           [[5, 5, 0, 0], [4, 4, 5, 0], [3, 3, 4, 5], [2, 2, 3, 4]],
           [[1, 2, 1, 0], [3, 2, 1, 0], [0, 1, 2, 1], [0, 0, 1, 2]], expected=[[0], [1]]),
    ]
    for i in range(6):
        m, n = rng.randint(2, 5), rng.randint(2, 5)
        A, B = _game(rng, m, n)
        t.append(fn(f"Random {m}x{n} game #{i + 1}", "iterated_dominance", A, B, hidden=True))
    t += [
        fn("Follow-up: a mixture dominates", "iterated_dominance_mixed", [[3, 0], [0, 3], [1, 1]], [[2, 1], [1, 0], [0, 1]],
           expected=[[0], [0]], **F),
        fn("Follow-up: the mixture only ties", "iterated_dominance_mixed", [[4, 0], [0, 4], [2, 2]], [[1, 0], [0, 1], [1, 0]],
           expected=[[0, 1, 2], [0, 1]], **F),
        fn("Follow-up: pure dominance still counts", "iterated_dominance_mixed", [[3, 0], [5, 1]], [[3, 5], [0, 1]],
           expected=[[1], [1]], **F),
        fn("Follow-up: a column dominated by a mixture", "iterated_dominance_mixed",
           [[1, 0, 2], [0, 1, 2]], [[4, 0, 1], [0, 4, 1]], expected=[[0, 1], [0, 1]], **F),
        fn("Follow-up: rock-paper-scissors", "iterated_dominance_mixed",
           [[0, -1, 1], [1, 0, -1], [-1, 1, 0]], [[0, 1, -1], [-1, 0, 1], [1, -1, 0]], expected=[[0, 1, 2], [0, 1, 2]], **F),
    ]
    for i in range(6):
        m, n = rng.randint(2, 3), rng.randint(2, 3)
        A, B = _game(rng, m, n, -6, 6)
        t.append(fn(f"Follow-up: random {m}x{n} game #{i + 1}", "iterated_dominance_mixed", A, B, hidden=True, **F))
    return t
