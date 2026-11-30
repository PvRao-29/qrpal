import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
F = {"tag": "Part 2", "rtol": 1e-9, "atol": 1e-9}
RPS = [[0, -1, 1], [1, 0, -1], [-1, 1, 0]]


def _unique(A):
    """Keep only games with unique optimal strategies (checked with the oracle's kernel enumeration)."""
    import os, runpy
    v = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify.py"))
    try:
        v["optimal_strategies"](A)
        return True
    except ValueError:
        return False


def tests():
    rng = random.Random(3605)
    t = [
        fn("Matching pennies", "game_value", [[1, -1], [-1, 1]], expected=0.0, **T),
        fn("Graphical 2x2", "game_value", [[2, -1], [-1, 1]], expected=0.2, **T),
        fn("Saddle point", "game_value", [[3, 1], [4, 2]], expected=2.0, **T),
        fn("Rock-paper-scissors", "game_value", RPS, expected=0.0, **T),
        fn("Identical rows", "game_value", [[1, 4], [1, 4], [3, 0]], expected=2.0, **T),
        fn("Single row", "game_value", [[5, -2, 7]], expected=-2.0, **T),
        fn("All entries negative", "game_value", [[-3, -7], [-6, -4]], expected=-5.0, **T),
        fn("Two rows, five columns: the column player has many optima", "game_value", [[1, 3, -1, 4, 0], [4, -2, 2, -3, 1]], **T),
        fn("Seven rows, two columns", "game_value", [[3, -2], [1, 1], [-1, 4], [2, 0], [0, 2], [2.5, -1], [-3, 5]], **T),
        fn("Constant game", "game_value", [[0.5, 0.5], [0.5, 0.5]], expected=0.5, **T),
    ]
    k = 0
    while k < 6:
        m, n = rng.choice([(3, 3), (4, 4), (5, 5), (6, 6), (4, 6), (6, 3), (2, 12), (12, 2)])
        A = [[round(rng.uniform(-10, 10), 2) for _ in range(n)] for _ in range(m)]
        k += 1
        t.append(fn(f"Random {m}x{n} game #{k}", "game_value", A, hidden=True, **T))
    t += [
        fn("Part 2: matching pennies", "optimal_strategies", [[1, -1], [-1, 1]], expected=[[0.5, 0.5], [0.5, 0.5]], **F),
        fn("Part 2: graphical 2x2", "optimal_strategies", [[2, -1], [-1, 1]], expected=[[0.4, 0.6], [0.4, 0.6]], **F),
        fn("Part 2: saddle point", "optimal_strategies", [[3, 1], [4, 2]], expected=[[0.0, 1.0], [0.0, 1.0]], **F),
        fn("Part 2: rock-paper-scissors", "optimal_strategies", RPS, expected=[[1 / 3] * 3, [1 / 3] * 3], **F),
        # weighted RPS: winning with rock pays 2, so the equilibrium is no longer uniform
        fn("Part 2: unequal stakes", "optimal_strategies", [[0, -1, 2], [1, 0, -1], [-2, 1, 0]],
           expected=[[0.25, 0.5, 0.25], [0.25, 0.5, 0.25]], **F),
        # graphical: columns 1 and 2 cross at x = 5/9, value 7/9; rows equalise at y = (0, 4/9, 5/9, 0, 0)
        fn("Part 2: two rows, five columns", "optimal_strategies", [[1, 3, -1, 4, 0], [4, -2, 3, -3, 2]],
           expected=[[5 / 9, 4 / 9], [0, 4 / 9, 5 / 9, 0, 0]], **F),
    ]
    k = 0
    while k < 6:
        m, n = rng.choice([(3, 3), (4, 4), (5, 5), (3, 5), (5, 4), (2, 9), (10, 2)])
        A = [[rng.randint(-20, 20) for _ in range(n)] for _ in range(m)]
        if _unique(A):
            k += 1
            t.append(fn(f"Part 2: random {m}x{n} game #{k}", "optimal_strategies", A, hidden=True, **F))
    return t
