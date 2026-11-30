import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
COMMUTE = [20, 40, 35, 15, 25]          # mean 27, sample variance 107.5, so s^2 / n = 21.5
TRAIN = [31, 29, 33, 30, 32, 28, 34, 27]


def tests():
    rng = random.Random(101)
    half = math.sqrt(21.5)
    t = [
        fn("Commutes, z = 1.96", "mean_ci", COMMUTE, 1.96, expected=[27 - 1.96 * half, 27 + 1.96 * half], **T),
        fn("Commutes, z = 1.645", "mean_ci", COMMUTE, 1.645, expected=[27 - 1.645 * half, 27 + 1.645 * half], **T),
        fn("Two points", "mean_ci", [1, 3], 2, expected=[0.0, 4.0], **T),
        fn("No spread", "mean_ci", [5, 5, 5, 5], 1.96, expected=[5.0, 5.0], **T),
        fn("One observation is not enough", "mean_ci", [7.5], 1.96, expected=None),
    ]
    for i, n in enumerate((6, 40)):
        xs = [round(rng.gauss(0.4, 2.5), 3) for _ in range(n)]
        t.append(fn(f"Random sample #{i + 1}", "mean_ci", xs, round(rng.uniform(1.0, 3.0), 3), hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: a 51% coin at two standard errors", "flips_needed", 0.51, 2, expected=10000, **F),
        fn("Follow-up: a 49% coin is just as hard", "flips_needed", 0.49, 2, expected=10000, **F),
        fn("Follow-up: a 60% coin, z = 1.96", "flips_needed", 0.6, 1.96, expected=97, **F),
        fn("Follow-up: a 70% coin, z = 2.5", "flips_needed", 0.7, 2.5, expected=40, **F),        # 39.0625 rounds up
        fn("Follow-up: a 53.7% coin, z = 2.5", "flips_needed", 0.537, 2.5, hidden=True, **F),
        fn("Follow-up: a 46.2% coin, z = 1.645", "flips_needed", 0.462, 1.645, hidden=True, **F),
        fn("Follow-up: t, small hand case", "two_sample_t", [1, 3], [2, 4, 6], expected=-2 / math.sqrt(7 / 3), **F, **T),
        fn("Follow-up: t, car vs train", "two_sample_t", COMMUTE, TRAIN, **F, **T),
        fn("Follow-up: t, one constant sample", "two_sample_t", [5, 5, 5], [1, 3], expected=3.0, **F, **T),
        fn("Follow-up: t, no spread at all", "two_sample_t", [1, 1], [2, 2], expected=None, **F),
        fn("Follow-up: t, a sample of one", "two_sample_t", [4.0], [2, 3, 5], expected=None, **F),
    ]
    for i, (na, nb) in enumerate(((4, 15), (25, 6))):
        a = [round(rng.gauss(1.0, 1.0), 3) for _ in range(na)]
        b = [round(rng.gauss(0.2, 4.0), 3) for _ in range(nb)]
        t.append(fn(f"Follow-up: t, unequal sizes #{i + 1}", "two_sample_t", a, b, hidden=True, **F, **T))
    return t
