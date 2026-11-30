import math
import random
from engine.spec import fn

P = {"rtol": 1e-9, "atol": 1e-12}
B = {"rtol": 1e-9, "atol": 0.0}
F = {"tag": "Follow-up"}
P2 = {"tag": "Part 2"}


def tests():
    rng = random.Random(909)
    s125 = math.log(1.25)
    t = [
        # one step, u = 1.25, d = 0.8, r = 0: continuation (5/9) * 20 = 11.11 > intrinsic 0
        fn("One step by hand", "american_put", 100, 100, 1, 0.0001, 0, s125, 1, **P),
        # the classic five-step tree: 4.49; and its converged value 4.28
        fn("Textbook five-step put", "american_put", 50, 50, 5 / 12, 0.1, 0, 0.4, 5, expected=4.49, rtol=2e-3),
        fn("Textbook five-step put, exactly", "american_put", 50, 50, 5 / 12, 0.1, 0, 0.4, 5, **P),
        fn("Textbook put, 500 steps", "american_put", 50, 50, 5 / 12, 0.1, 0, 0.4, 500, expected=4.283, rtol=5e-4),
        fn("Deep in the money: exercise at once", "american_put", 40, 100, 1, 0.1, 0, 0.2, 200, expected=60.0, **P),
        fn("With a dividend yield", "american_put", 100, 105, 2, 0.04, 0.03, 0.3, 300, **P),
        fn("Too coarse for the drift", "american_put", 100, 100, 1, 0.2, 0, 0.01, 2, expected=None),
        fn("Long-dated, 1500 steps", "american_put", 100, 100, 5, 0.06, 0.0, 0.25, 1500, **P),
    ]
    for i in range(3):
        S = round(rng.uniform(20, 200), 2)
        t.append(fn(f"Random put #{i + 1}", "american_put", S, round(S * rng.uniform(0.7, 1.4), 2),
                    round(rng.uniform(0.1, 3), 3), round(rng.uniform(0.01, 0.12), 4), round(rng.uniform(0, 0.04), 4),
                    round(rng.uniform(0.1, 0.6), 3), rng.choice([9, 14, 200, 800]), hidden=True, **P))
    t += [
        fn("Part 2: textbook boundary", "exercise_boundary", 50, 50, 5 / 12, 0.1, 0, 0.4, 5, **P2, **B),
        fn("Part 2: one step never exercises", "exercise_boundary", 100, 100, 1, 0.05, 0, 0.2, 1,
           expected=[None], **P2, **B),
        fn("Part 2: ten steps", "exercise_boundary", 100, 100, 1, 0.05, 0, 0.2, 10, **P2, **B),
        fn("Part 2: dividends push the boundary down", "exercise_boundary", 100, 100, 1, 0.05, 0.04, 0.2, 12, **P2, **B),
        fn("Part 2: deep in the money, exercised at the root", "exercise_boundary", 40, 100, 0.5, 0.1, 0, 0.2, 6,
           **P2, **B),
        fn("Part 2: a hundred steps", "exercise_boundary", 80, 90, 1, 0.08, 0.01, 0.3, 100, **P2, **B),
    ]
    for i in range(2):
        S = round(rng.uniform(50, 150), 2)
        t.append(fn(f"Part 2: random boundary #{i + 1}", "exercise_boundary", S, round(S * rng.uniform(0.8, 1.3), 2),
                    round(rng.uniform(0.2, 2), 3), round(rng.uniform(0.02, 0.1), 4), round(rng.uniform(0, 0.03), 4),
                    round(rng.uniform(0.15, 0.5), 3), rng.choice([13, 60]), hidden=True, **P2, **B))
    t += [
        fn("Follow-up: premium of the textbook put", "early_exercise_premium", 50, 50, 5 / 12, 0.1, 0, 0.4, 5, **F, **P),
        fn("Follow-up: premium grows with the rate", "early_exercise_premium", 100, 100, 1, 0.15, 0, 0.2, 400, **F, **P),
        fn("Follow-up: tiny premium with a big yield", "early_exercise_premium", 100, 100, 1, 0.01, 0.08, 0.2, 400, **F, **P),
    ]
    for i in range(2):
        S = round(rng.uniform(50, 150), 2)
        t.append(fn(f"Follow-up: random premium #{i + 1}", "early_exercise_premium", S, round(S * rng.uniform(0.8, 1.3), 2),
                    round(rng.uniform(0.2, 2), 3), round(rng.uniform(0.02, 0.1), 4), round(rng.uniform(0, 0.03), 4),
                    round(rng.uniform(0.15, 0.5), 3), rng.choice([11, 300]), hidden=True, **F, **P))
    return t
