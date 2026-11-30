import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(505)
    t = [
        fn("Standard normal, fourth moment", "normal_moment", 0, 1, 4, expected=3.0, **T),
        fn("Mean zero, sigma 2, fourth moment", "normal_moment", 0, 2, 4, expected=48.0, **T),       # 3 sigma^4
        fn("Third moment with a mean", "normal_moment", 1, 2, 3, expected=13.0, **T),                # mu^3 + 3 mu sigma^2
        fn("Odd moment, mean zero", "normal_moment", 0, 3, 5, expected=0.0, **T),
        fn("Zeroth moment", "normal_moment", 2.5, 1.5, 0, expected=1.0, **T),
        fn("No randomness", "normal_moment", 2, 0, 5, expected=32.0, **T),
    ]
    for i in range(3):
        t.append(fn(f"Random moment #{i + 1}", "normal_moment", round(rng.uniform(-2, 2), 3),
                    round(rng.uniform(0.2, 2), 3), rng.randint(3, 12), hidden=True, **T))
    t.append(fn("Twentieth moment", "normal_moment", 0.7, 1.3, 20, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: |X - Y|, sds 1 and 2", "expected_abs_diff", 0, 1, 0, 2, 0, expected=math.sqrt(10 / math.pi), **F, **T),
        fn("Follow-up: max of two independent standard normals", "expected_max", 0, 1, 0, 1, 0, expected=1 / math.sqrt(math.pi), **F, **T),
        fn("Follow-up: max, correlation 0.5", "expected_max", 0, 1, 0, 1, 0.5, expected=math.sqrt(0.5 / math.pi), **F, **T),
        fn("Follow-up: |X - Y| with different means", "expected_abs_diff", 1.5, 2, -0.5, 1, 0.6, expected=2.16645405823263, **F, **T),
        fn("Follow-up: max with different means", "expected_max", 1.5, 2, -0.5, 1, 0.6, expected=1.58322702911631, **F, **T),
        fn("Follow-up: X - Y is a constant", "expected_max", 1, 2, 4, 2, 1, expected=4.0, **F, **T),
    ]
    for i in range(2):
        t.append(fn(f"Follow-up: random |X - Y| #{i + 1}", "expected_abs_diff", round(rng.uniform(-2, 2), 3),
                    round(rng.uniform(0.2, 3), 3), round(rng.uniform(-2, 2), 3), round(rng.uniform(0.2, 3), 3),
                    round(rng.uniform(-0.9, 0.9), 3), hidden=True, **F, **T))
    for i in range(2):
        t.append(fn(f"Follow-up: random max #{i + 1}", "expected_max", round(rng.uniform(-2, 2), 3),
                    round(rng.uniform(0.2, 3), 3), round(rng.uniform(-2, 2), 3), round(rng.uniform(0.2, 3), 3),
                    round(rng.uniform(-0.9, 0.9), 3), hidden=True, **F, **T))
    return t
