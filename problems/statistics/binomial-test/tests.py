import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(303)
    t = [
        fn("Dead centre", "p_value", 10, 5, 0.5, expected=1.0, **T),
        fn("60 heads in 100", "p_value", 100, 60, 0.5, expected=0.05688793364098079, **T),      # 2 P(X >= 60)
        fn("15 heads in 20", "p_value", 20, 15, 0.5, expected=5425 / 131072, **T),               # 2 * 21700 / 2^20
        fn("All heads, 12 flips", "p_value", 12, 12, 0.5, expected=1 / 2048, **T),               # 2 / 2^12
        fn("Skewed null: 3 of 10 at p0 = 0.2", "p_value", 10, 3, 0.2, expected=839013 / 1953125, **T),
        fn("Skewed null: 0 of 10 at p0 = 0.3", "p_value", 10, 0, 0.3, expected=0.0388396033, **T),
        fn("A single trial", "p_value", 1, 0, 0.9, expected=0.1, **T),
    ]
    # skewed nulls on which "double the smaller tail" and "as far from the mean" both give other numbers
    for i, (n, k, p0) in enumerate(((30, 4, 0.25), (67, 30, 0.32), (54, 6, 0.24), (47, 35, 0.88))):
        t.append(fn(f"Skewed null, hidden #{i + 1}", "p_value", n, k, p0, hidden=True, **T))
    t.append(fn("Large n", "p_value", 500, 270, 0.5, hidden=True, **T))
    # deep in the tail: the pmf is ~1e-298 (a normal double) while p0^k = 1e-400 underflows. Pinned from exact
    # Fraction arithmetic (verify.py).
    t.append(fn("Deep in the tail", "p_value", 500, 400, 0.1, expected=5.57751527821978e-298, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: 60 heads in 100 is z = 2", "z_test_p_value", 100, 60, 0.5, expected=0.04550026389635842, **F, **T),
        fn("Follow-up: dead centre", "z_test_p_value", 10, 5, 0.5, expected=1.0, **F, **T),
        fn("Follow-up: 220 heads in 400 is also z = 2", "z_test_p_value", 400, 220, 0.5, expected=0.04550026389635842, **F, **T),
        fn("Follow-up: below the mean", "z_test_p_value", 50, 10, 0.3, **F, **T),
    ]
    for i in range(3):
        n = rng.randint(20, 400)
        p0 = round(rng.uniform(0.1, 0.9), 2)
        k = min(n, max(0, round(n * p0 + rng.uniform(-3, 3) * math.sqrt(n * p0 * (1 - p0)))))
        t.append(fn(f"Follow-up: random null #{i + 1}", "z_test_p_value", n, k, p0, hidden=True, **F, **T))
    return t
