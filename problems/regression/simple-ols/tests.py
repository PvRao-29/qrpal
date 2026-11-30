import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
F = {"tag": "Follow-up", **T}


def _cloud(rng, n, a, b, noise):
    x = [round(rng.uniform(-5, 5), 2) for _ in range(n)]
    y = [round(a + b * v + rng.gauss(0, noise), 2) for v in x]
    return x, y


def tests():
    rng = random.Random(51)
    t = [
        fn("Five points", "simple_ols", [1, 2, 3, 4, 5], [2, 4, 5, 4, 5], expected=[2.2, 0.6, 0.6], **T),
        fn("Points exactly on a line", "simple_ols", [0, 1, 2, 3], [3, 1, -1, -3], expected=[3.0, -2.0, 1.0], **T),
        fn("Two points", "simple_ols", [1, 3], [2, 8], expected=[-1.0, 3.0, 1.0], **T),
        fn("Symmetric cloud, no linear relation", "simple_ols", [-1, 0, 1], [1, 0, 1], expected=[2 / 3, 0.0, 0.0], **T),
        fn("Every x the same", "simple_ols", [2, 2, 2], [1, 2, 3], expected=None, **T),
        fn("Every y the same", "simple_ols", [1, 2, 3, 4], [5, 5, 5, 5], expected=[5.0, 0.0, 0.0], **T),
        fn("Noisy downward trend", "simple_ols", [0.5, 1.5, 2.0, 3.5, 4.0, 6.0], [4.1, 3.2, 3.6, 1.9, 2.4, 0.3], **T),
    ]
    for i, (n, a, b, noise) in enumerate([(8, 1.0, 2.0, 1.0), (60, 0.0, 0.05, 3.0), (200, 10.0, -1.5, 6.0)]):
        x, y = _cloud(rng, n, a, b, noise)
        t.append(fn(f"Random cloud #{i + 1}", "simple_ols", x, y, hidden=True, **T))
    t += [
        fn("Follow-up: the five points, reversed", "reverse_slope", 0.6, 0.6, expected=1.0, **F),
        fn("Follow-up: steep line, half the variance explained", "reverse_slope", 2.0, 0.5, expected=0.25, **F),
        fn("Follow-up: perfect fit, negative slope", "reverse_slope", -0.5, 1.0, expected=-2.0, **F),
        fn("Follow-up: zero slope", "reverse_slope", 0.0, 0.0, expected=0.0, **F),
        fn("Follow-up: slope from rho and two sds", "slope_from_stats", 0.5, 2.0, 3.0, expected=0.75, **F),
        fn("Follow-up: standard units, slope is rho", "slope_from_stats", -0.8, 1.0, 1.0, expected=-0.8, **F),
    ]
    for i in range(2):
        slope = round(rng.choice([-1, 1]) * rng.uniform(0.1, 5.0), 3)
        t.append(fn(f"Follow-up: random reverse slope #{i + 1}", "reverse_slope", slope, round(rng.uniform(0.02, 0.98), 3), hidden=True, **F))
    for i in range(2):
        t.append(fn(f"Follow-up: random stats #{i + 1}", "slope_from_stats", round(rng.uniform(-0.95, 0.95), 3),
                    round(rng.uniform(0.2, 5.0), 3), round(rng.uniform(0.2, 5.0), 3), hidden=True, **F))
    return t
