import math
import random
from engine.spec import fn

P = 10 ** 9 + 7
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(1507)
    t = [
        fn("Two by two, below the diagonal", "paths_avoiding", 2, 2, 1, P, expected=2),
        fn("Three right, one up", "paths_avoiding", 3, 1, 1, P, expected=3),
        fn("Room for one above the diagonal", "paths_avoiding", 3, 4, 2, P, expected=14),
        fn("Endpoint on the barrier", "paths_avoiding", 2, 3, 1, P, expected=0),
        fn("Catalan: n = 10", "paths_avoiding", 10, 10, 1, P, expected=16796),
        fn("Barrier out of reach", "paths_avoiding", 3, 2, 50, P, expected=10),
        fn("Empty path", "paths_avoiding", 0, 0, 1, P, expected=1),
        fn("Only up-steps, barrier at 3", "paths_avoiding", 0, 2, 3, P, expected=1),
    ]
    for i in range(3):
        a, b = rng.randint(50, 1500), rng.randint(50, 1500)
        t.append(fn(f"Random grid #{i + 1}", "paths_avoiding", a, b, max(1, b - a + rng.randint(1, 40)), P, hidden=True))
    t.append(fn("A million each way", "paths_avoiding", 10 ** 6, 10 ** 6, 1, P, hidden=True))
    t.append(fn("Lopsided, other prime", "paths_avoiding", 900000, 300000, 7, 998244353, hidden=True))
    t.append(fn("Small prime just above a + b", "paths_avoiding", 60, 40, 5, 101, hidden=True))
    t += [
        fn("Follow-up: a band of width 3", "paths_in_band", 3, 3, 2, 2, P, expected=8, **F),
        fn("Follow-up: a narrow band", "paths_in_band", 2, 2, 2, 1, P, expected=1, **F),
        fn("Follow-up: lower barrier never reached", "paths_in_band", 4, 4, 10, 1, P, expected=14, **F),
        fn("Follow-up: no room at all", "paths_in_band", 2, 2, 1, 1, P, expected=0, **F),
        fn("Follow-up: wide band equals no band", "paths_in_band", 6, 5, 40, 40, P, expected=math.comb(11, 5), **F),
        fn("Follow-up: width 5", "paths_in_band", 7, 6, 3, 3, P, **F),
    ]
    for i in range(3):
        a = rng.randint(200, 1500)
        b = a + rng.randint(-5, 5)
        s_, t_ = rng.randint(1, 12) + max(0, a - b), rng.randint(1, 12) + max(0, b - a)
        t.append(fn(f"Follow-up: random band #{i + 1}", "paths_in_band", a, b, s_, t_, P, hidden=True, **F))
    t.append(fn("Follow-up: a million steps in a band of width 9", "paths_in_band", 500000, 500000, 5, 5, P,
                hidden=True, **F))
    t.append(fn("Follow-up: a million each way, wide band", "paths_in_band", 10 ** 6, 10 ** 6, 3000, 2000, P,
                hidden=True, **F))
    return t
