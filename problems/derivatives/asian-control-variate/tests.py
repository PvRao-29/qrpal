import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
P2 = {"tag": "Part 2"}
P3 = {"tag": "Part 3"}


def _normals(seed, m, n):
    rng = random.Random(seed)
    return [[round(rng.gauss(0, 1), 6) for _ in range(n)] for _ in range(m)]


def tests():
    rng = random.Random(2020)
    z12 = _normals(1, 2000, 12)
    z52 = _normals(2, 500, 52)
    t = [
        fn("One fixing is a vanilla call", "geometric_asian_call", 100, 100, 1, 0.05, 0, 0.2, 1,
           expected=10.450583572185565, **T),
        fn("Monthly fixings", "geometric_asian_call", 100, 100, 1, 0.05, 0, 0.2, 12, **T),
        fn("Daily fixings, dividends", "geometric_asian_call", 50, 48, 1, 0.03, 0.02, 0.35, 365, **T),
        fn("Out of the money, short", "geometric_asian_call", 100, 120, 0.25, 0.02, 0.0, 0.3, 20, **T),
        fn("Random geometric", "geometric_asian_call", round(rng.uniform(20, 200), 2), round(rng.uniform(20, 200), 2),
           round(rng.uniform(0.1, 3), 3), 0.04, 0.01, round(rng.uniform(0.1, 0.6), 3), rng.randint(2, 100), hidden=True, **T),
        fn("Part 2: two paths by hand", "asian_mc", 100, 100, 1, 0.05, 0, 0.2, [[0.5], [-1.0]], **P2, **T),
        fn("Part 2: monthly, 2000 paths", "asian_mc", 100, 100, 1, 0.05, 0, 0.2, z12, **P2, **T),
        fn("Part 2: weekly, 500 paths", "asian_mc", 80, 85, 1, 0.02, 0.01, 0.4, z52, **P2, **T),
        fn("Part 2: all out of the money", "asian_mc", 100, 200, 0.1, 0.0, 0.0, 0.1, z12[:50], expected=[0.0, 0.0], **P2, **T),
        fn("Part 2: hidden", "asian_mc", 60, 55, 2, 0.03, 0.0, 0.3, _normals(3, 300, 24), hidden=True, **P2, **T),
        fn("Part 3: control variate, monthly", "asian_cv", 100, 100, 1, 0.05, 0, 0.2, z12, **P3, **T),
        fn("Part 3: control variate, weekly", "asian_cv", 80, 85, 1, 0.02, 0.01, 0.4, z52, **P3, **T),
        fn("Part 3: degenerate control", "asian_cv", 100, 200, 0.1, 0.0, 0.0, 0.1, z12[:50], **P3, **T),
        fn("Part 3: one fixing, the control is the payoff", "asian_cv", 100, 100, 1, 0.05, 0, 0.2, _normals(4, 100, 1),
           **P3, **T),
        fn("Part 3: hidden", "asian_cv", 60, 55, 2, 0.03, 0.0, 0.3, _normals(3, 300, 24), hidden=True, **P3, **T),
        fn("Part 3: hidden, daily", "asian_cv", 100, 95, 0.5, 0.01, 0.0, 0.25, _normals(5, 120, 125), hidden=True, **P3, **T),
    ]
    return t
