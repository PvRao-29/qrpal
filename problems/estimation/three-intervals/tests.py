import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-300}


def tests():
    rng = random.Random(4511)
    t = [
        fn("Wald, five in ten", "wald_interval", 5, 10, 2.0, expected=[0.5 - 2 * math.sqrt(0.025), 0.5 + 2 * math.sqrt(0.025)], **T),
        fn("Wald, no successes: a point", "wald_interval", 0, 10, 1.96, expected=[0.0, 0.0], **T),
        fn("Wald runs below zero", "wald_interval", 1, 20, 1.96, **T),
        fn("Score, five in ten", "score_interval", 5, 10, 2.0, **T),
        # k = 0: the roots are 0 and z^2 / (n + z^2)
        fn("Score, no successes", "score_interval", 0, 10, 2.0, expected=[0.0, 4 / 14], **T),
        fn("Score, all successes", "score_interval", 10, 10, 2.0, expected=[10 / 14, 1.0], **T),
        fn("Score, one trial", "score_interval", 1, 1, 1.96, **T),
        # lower end about 3.7e-14: centre - half keeps only a few digits of it
        fn("Score, one in a trillion", "score_interval", 1, 10 ** 12, 5.0, **T),
        fn("Score, one in a billion", "score_interval", 1, 10 ** 9, 1.96, **T),
    ]
    for i in range(4):
        n = rng.choice([7, 50, 1000, 10 ** 6])
        k = rng.randint(0, n) if i < 3 else rng.randint(0, 3)
        z = rng.choice([1.0, 1.644854, 1.959964, 2.575829])
        t.append(fn(f"Wald, hidden #{i + 1}", "wald_interval", k, n, z, hidden=True, **T))
        t.append(fn(f"Score, hidden #{i + 1}", "score_interval", k, n, z, hidden=True, **T))
    t.append(fn("Score, nearly all successes, hidden", "score_interval", 10 ** 9 - 2, 10 ** 9, 3.0, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        # k = 0: n log(1 - p) = -z^2 / 2
        fn("Follow-up: no successes", "lr_interval", 0, 10, 2.0, expected=[0.0, 1 - math.exp(-0.2)], **F, **T),
        fn("Follow-up: all successes", "lr_interval", 10, 10, 1.96, expected=[math.exp(-1.96 ** 2 / 20), 1.0], **F, **T),
        fn("Follow-up: five in ten", "lr_interval", 5, 10, 2.0, **F, **T),
        fn("Follow-up: three in seven", "lr_interval", 3, 7, 1.0, **F, **T),
        # n log(1 - p) with n = 1e12 needs log1p, and p = 1 - exp(...) needs expm1
        fn("Follow-up: none in a trillion", "lr_interval", 0, 10 ** 12, 1.96, expected=[0.0, -math.expm1(-1.96 ** 2 / 2e12)], **F, **T),
        fn("Follow-up: one in a trillion", "lr_interval", 1, 10 ** 12, 5.0, **F, **T),
        fn("Follow-up: half of a hundred thousand", "lr_interval", 50000, 100000, 1.96, **F, **T),
    ]
    for i in range(4):
        n = rng.choice([3, 40, 5000, 10 ** 8])
        k = rng.randint(0, n) if i % 2 else min(n, rng.randint(1, 4))
        t.append(fn(f"Follow-up: hidden #{i + 1}", "lr_interval", k, n, rng.choice([1.0, 1.959964, 3.0]), hidden=True, **F, **T))
    return t
