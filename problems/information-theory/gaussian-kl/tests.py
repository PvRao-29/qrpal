import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up"}


def _r(x, d=4):
    return round(x, d)


def _pd(rng, d):
    a = [[_r(rng.gauss(0, 1), 3) for _ in range(d)] for _ in range(d)]
    return [[_r(sum(a[i][k] * a[j][k] for k in range(d)) + (0.2 if i == j else 0.0), 6) for j in range(d)]
            for i in range(d)]


def tests():
    rng = random.Random(3502)
    t = [
        fn("Means one standard deviation apart", "kl_normal", 0.0, 1.0, 1.0, 1.0, expected=0.5, **T),
        # 1/2 (1/4 - 1 - log(1/4))
        fn("p half as wide as q", "kl_normal", 0.0, 1.0, 0.0, 2.0, expected=math.log(2) - 0.375, **T),
        # 1/2 (4 - 1 - log 4): the same pair in the other order
        fn("p twice as wide as q", "kl_normal", 0.0, 2.0, 0.0, 1.0, expected=1.5 - math.log(2), **T),
        fn("Identical distributions", "kl_normal", 1.5, 0.3, 1.5, 0.3, expected=0.0, **T),
        fn("Shift measured in q's units", "kl_normal", 2.0, 1.0, 0.0, 4.0, **T),
        fn("A spike against a wide prior", "kl_normal", 0.0, 1e-6, 3.0, 1000.0, **T),
        fn("Spreads one part in a thousand apart", "kl_normal", 0.0, 1.0, 0.0, 1.001, **T),
        # 0.5 from the shifted coordinate plus 1.5 - log 2 from the wide one
        fn("Two independent coordinates", "kl_diag_normal", [0.0, 0.0], [1.0, 2.0], [1.0, 0.0], [1.0, 1.0],
           expected=2 - math.log(2), **T),
        fn("Diagonal, identical", "kl_diag_normal", [1.0, -2.0, 3.0], [0.5, 1.0, 2.0], [1.0, -2.0, 3.0],
           [0.5, 1.0, 2.0], expected=0.0, **T),
    ]
    for i in range(3):
        t.append(fn(f"Random pair #{i + 1}", "kl_normal", _r(rng.uniform(-3, 3)), _r(math.exp(rng.uniform(-2, 2))),
                    _r(rng.uniform(-3, 3)), _r(math.exp(rng.uniform(-2, 2))), hidden=True, **T))
    t.append(fn("Spreads one part in ten thousand apart", "kl_normal", 0.25, 2.0, 0.25, 2.0002, hidden=True, **T))
    t.append(fn("A huge spread against a narrow q", "kl_normal", 0.0, 1000.0, 0.0, 0.001, hidden=True, **T))
    d = 50
    t.append(fn("Diagonal, 50 coordinates", "kl_diag_normal", [_r(rng.gauss(0, 1)) for _ in range(d)],
                [_r(math.exp(rng.uniform(-1, 1))) for _ in range(d)], [_r(rng.gauss(0, 1)) for _ in range(d)],
                [_r(math.exp(rng.uniform(-1, 1))) for _ in range(d)], hidden=True, **T))
    t.append(fn("Diagonal, very different scales", "kl_diag_normal", [0.0, 1e3, -5.0], [1e-3, 1e2, 1.0],
                [0.0, 0.0, -5.0], [1.0, 1e3, 1.0], hidden=True, **T))

    t += [
        fn("Follow-up: diagonal matrices", "kl_mvn", [0.0, 0.0], [[1.0, 0.0], [0.0, 4.0]], [1.0, 0.0],
           [[1.0, 0.0], [0.0, 1.0]], expected=2 - math.log(2), **F, **T),
        # S2^-1 = [[2, -1], [-1, 2]] / 3: trace 4/3, Mahalanobis 2/3, log det S2 = log 3
        fn("Follow-up: correlated q", "kl_mvn", [0.0, 0.0], [[1.0, 0.0], [0.0, 1.0]], [1.0, 1.0],
           [[2.0, 1.0], [1.0, 2.0]], expected=0.5 * math.log(3), **F, **T),
        fn("Follow-up: identical in three dimensions", "kl_mvn", [1.0, 2.0, 3.0],
           [[2.0, 0.5, 0.1], [0.5, 1.0, 0.2], [0.1, 0.2, 0.5]], [1.0, 2.0, 3.0],
           [[2.0, 0.5, 0.1], [0.5, 1.0, 0.2], [0.1, 0.2, 0.5]], expected=0.0, **F, **T),
        fn("Follow-up: one dimension", "kl_mvn", [0.0], [[4.0]], [1.0], [[1.0]], **F, **T),
        fn("Follow-up: correlated p, independent q", "kl_mvn", [0.0, 0.0], [[1.0, 0.8], [0.8, 1.0]], [0.0, 0.0],
           [[1.0, 0.0], [0.0, 1.0]], hidden=True, **F, **T),
    ]
    for d in (3, 4):
        t.append(fn(f"Follow-up: random {d}-dimensional pair", "kl_mvn", [_r(rng.gauss(0, 1)) for _ in range(d)],
                    _pd(rng, d), [_r(rng.gauss(0, 1)) for _ in range(d)], _pd(rng, d), hidden=True, **F, **T))
    return t
