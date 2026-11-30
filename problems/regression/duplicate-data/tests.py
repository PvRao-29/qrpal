import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up", **T}


def tests():
    rng = random.Random(53)
    t = [
        fn("Five points, slope, data doubled", "after_duplication", 0.6, math.sqrt(0.08), 5, 2, 2,
           expected=[0.6, math.sqrt(0.03), 0.6 / math.sqrt(0.03)], **T),
        fn("One copy is the original data", "after_duplication", 1.5, 0.5, 20, 3, 1, expected=[1.5, 0.5, 3.0], **T),
        fn("Ten rows, two coefficients, doubled", "after_duplication", 2.0, 0.5, 10, 2, 2, expected=[2.0, 1 / 3, 6.0], **T),
        fn("One spare degree of freedom, doubled", "after_duplication", 1.0, 2.0, 3, 2, 2, expected=[1.0, 1.0, 1.0], **T),
        fn("Zero coefficient, five copies", "after_duplication", 0.0, 1.0, 12, 3, 5, expected=[0.0, math.sqrt(9 / 57), 0.0], **T),
        fn("Large sample, four copies", "after_duplication", -0.05, 0.02, 1000, 2, 4, **T),
    ]
    for i in range(4):
        p = rng.randint(1, 8)
        n = p + rng.randint(1, 60)
        beta = round(rng.uniform(-3, 3), 3)
        se = round(rng.uniform(0.05, 2.0), 3)
        t.append(fn(f"Random regression #{i + 1}", "after_duplication", beta, se, n, p, rng.randint(2, 12), hidden=True, **T))
    t += [
        fn("Follow-up: R-squared on the doubled five points", "r2_after_duplication", 0.6, 2, expected=0.6, **F),
        fn("Follow-up: adjusted R-squared, five points", "adjusted_r2", 0.6, 5, 2, expected=7 / 15, **F),
        fn("Follow-up: adjusted R-squared, five points doubled", "adjusted_r2", 0.6, 10, 2, expected=0.55, **F),
        fn("Follow-up: adjusted R-squared can be negative", "adjusted_r2", 0.1, 12, 4, expected=-0.2375, **F),
        fn("Follow-up: perfect fit stays perfect", "adjusted_r2", 1.0, 8, 3, expected=1.0, **F),
        fn("Follow-up: random R-squared, many copies", "r2_after_duplication", round(rng.uniform(0.05, 0.95), 3), rng.randint(2, 20), hidden=True, **F),
    ]
    for i in range(3):
        p = rng.randint(1, 8)
        n = p + rng.randint(1, 80)
        t.append(fn(f"Follow-up: random adjusted R-squared #{i + 1}", "adjusted_r2", round(rng.uniform(0.02, 0.98), 3), n, p, hidden=True, **F))
    return t
