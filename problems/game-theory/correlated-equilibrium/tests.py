import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
P2 = {"tag": "Part 2", "rtol": 1e-9, "atol": 1e-9}
CA, CB = [[6, 2], [7, 0]], [[6, 7], [2, 0]]
RPS_A = [[0, -1, 1], [1, 0, -1], [-1, 1, 0]]
RPS_B = [[-v for v in row] for row in RPS_A]
# Shapley's game: rock-paper-scissors with ties paying 0 and wins 1, losses 0, as a general-sum game
SH_A = [[0, 0, 1], [1, 0, 0], [0, 1, 0]]
SH_B = [[0, 1, 0], [0, 0, 1], [1, 0, 0]]


def tests():
    rng = random.Random(3613)
    t = [
        fn("Chicken: the traffic light", "is_correlated_equilibrium", CA, CB, [[1 / 3, 1 / 3], [1 / 3, 0]], expected=True),
        fn("Chicken: always swerve", "is_correlated_equilibrium", CA, CB, [[1, 0], [0, 0]], expected=False),
        fn("Chicken: a pure Nash equilibrium", "is_correlated_equilibrium", CA, CB, [[0, 1], [0, 0]], expected=True),
        fn("Chicken: the mixed Nash equilibrium", "is_correlated_equilibrium", CA, CB,
           [[4 / 9, 2 / 9], [2 / 9, 1 / 9]], expected=True),
        fn("Not a distribution", "is_correlated_equilibrium", CA, CB, [[0.5, 0.25], [0.25, 0.1]], expected=False),
        fn("Matching pennies: only uniform works", "is_correlated_equilibrium", [[1, -1], [-1, 1]], [[-1, 1], [1, -1]],
           [[0.3, 0.2], [0.2, 0.3]], expected=False),
        fn("Shapley's game: off-diagonal uniform", "is_correlated_equilibrium", SH_A, SH_B,
           [[0, 1 / 6, 1 / 6], [1 / 6, 0, 1 / 6], [1 / 6, 1 / 6, 0]], expected=True),
        fn("Part 2: chicken, best welfare", "ce_optimum", CA, CB, 1, 1, expected=10.5, **P2),
        fn("Part 2: chicken, best for the row player", "ce_optimum", CA, CB, 1, 0, expected=7.0, **P2),
        fn("Part 2: chicken, worst welfare", "ce_optimum", CA, CB, -1, -1, **P2),
        fn("Part 2: prisoner's dilemma", "ce_optimum", [[3, 0], [5, 1]], [[3, 5], [0, 1]], 1, 1, expected=2.0, **P2),
        fn("Part 2: battle of the sexes", "ce_optimum", [[2, 0], [0, 1]], [[1, 0], [0, 2]], 1, 1, expected=3.0, **P2),
        fn("Part 2: rock-paper-scissors", "ce_optimum", RPS_A, RPS_B, 1, 0, expected=0.0, **P2),
        # off-diagonal play gives each player 1/2: total 1, above the Nash welfare of 2/3
        fn("Part 2: Shapley's game", "ce_optimum", SH_A, SH_B, 1, 1, expected=1.0, **P2),
        fn("Part 2: one row", "ce_optimum", [[1, 5, 3]], [[2, 0, 7]], 1, 1, expected=10.0, **P2),
        fn("Part 2: weighted welfare", "ce_optimum", CA, CB, 2, -1, **P2),
    ]
    for i in range(3):
        m, n = rng.randint(2, 3), rng.randint(2, 3)
        A = [[rng.randint(-9, 9) for _ in range(n)] for _ in range(m)]
        B = [[rng.randint(-9, 9) for _ in range(n)] for _ in range(m)]
        P = [[rng.random() for _ in range(n)] for _ in range(m)]
        s = sum(map(sum, P))
        t.append(fn(f"Random check #{i + 1}", "is_correlated_equilibrium", A, B, [[v / s for v in r] for r in P], hidden=True))
    for i in range(6):
        m, n = rng.randint(2, 4), rng.randint(2, 4)
        A = [[rng.randint(-20, 20) for _ in range(n)] for _ in range(m)]
        B = [[rng.randint(-20, 20) for _ in range(n)] for _ in range(m)]
        w = rng.choice([(1, 1), (1, 0), (0, 1), (-1, -1), (1, 2)])
        t.append(fn(f"Part 2: random {m}x{n} game #{i + 1}", "ce_optimum", A, B, *w, hidden=True, **P2))
    return t
