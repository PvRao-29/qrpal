import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F1 = {"tag": "Follow-up", **T}
F2 = {"tag": "Follow-up 2", "rtol": 1e-6, "atol": 1e-9}

FACT_X = [[-1, -1], [-1, 1], [1, -1], [1, 1]]
FACT_Y = [1, 2, 4, 9]
ANAT_X = [[-2, -1], [-1, -1], [0, 0], [1, 1], [2, 1]]      # y = 1 + 2*x1 - 3*x2 + e, with e orthogonal to both
ANAT_Y = [1, 0, 3, -2, 3]


def _design(rng, n, k, common):
    shift = [rng.uniform(-1, 1) for _ in range(k)]
    beta = [rng.uniform(-2, 2) for _ in range(k + 1)]
    X, y = [], []
    for _ in range(n):
        z = rng.gauss(0, 1)
        row = [round(shift[m] + common * z + math.sqrt(1 - common * common) * rng.gauss(0, 1), 3) for m in range(k)]
        X.append(row)
        y.append(round(beta[0] + sum(b * v for b, v in zip(beta[1:], row)) + rng.gauss(0, 1), 3))
    return X, y


def tests():
    rng = random.Random(54)
    t = [
        fn("Positive effect, positive correlation", "short_slope", 1.0, 2.0, 0.5, 1.0, 3.0, expected=4.0, **T),
        fn("Uncorrelated regressors: no bias", "short_slope", 1.5, -2.0, 0.0, 2.0, 5.0, expected=1.5, **T),
        fn("The bias cancels the effect", "short_slope", 1.0, -2.0, 0.5, 1.0, 1.0, expected=0.0, **T),
        fn("The sign flips", "short_slope", 0.5, -1.0, 0.8, 1.0, 2.0, expected=-1.1, **T),
        fn("x1 does nothing but proxies for x2", "short_slope", 0.0, 3.0, 0.6, 2.0, 1.0, expected=0.9, **T),
    ]
    for i in range(3):
        t.append(fn(f"Random model #{i + 1}", "short_slope", round(rng.uniform(-3, 3), 3), round(rng.uniform(-3, 3), 3),
                    round(rng.uniform(-0.95, 0.95), 3), round(rng.uniform(0.2, 4), 3), round(rng.uniform(0.2, 4), 3), hidden=True, **T))
    t += [
        fn("Follow-up: noise as large as the signal", "attenuated_slope", 2.0, 1.0, 1.0, expected=1.0, **F1),
        fn("Follow-up: no measurement noise", "attenuated_slope", 1.5, 4.0, 0.0, expected=1.5, **F1),
        fn("Follow-up: mostly noise", "attenuated_slope", -3.0, 1.0, 3.0, expected=-0.75, **F1),
    ]
    for i in range(2):
        t.append(fn(f"Follow-up: random noise level #{i + 1}", "attenuated_slope", round(rng.uniform(-3, 3), 3),
                    round(rng.uniform(0.1, 5), 3), round(rng.uniform(0.1, 5), 3), hidden=True, **F1))
    t += [
        fn("Follow-up 2: orthogonal design", "partial_slope", FACT_X, FACT_Y, 0, expected=2.5, **F2),
        fn("Follow-up 2: correlated columns, first", "partial_slope", ANAT_X, ANAT_Y, 0, expected=2.0, **F2),
        fn("Follow-up 2: correlated columns, second", "partial_slope", ANAT_X, ANAT_Y, 1, expected=-3.0, **F2),
        fn("Follow-up 2: a single column is simple regression", "partial_slope", [[1], [2], [3], [4], [5]], [2, 4, 5, 4, 5], 0, expected=0.6, **F2),
    ]
    for i, (n, k, common) in enumerate([(15, 2, 0.8), (30, 4, 0.6), (50, 5, 0.3)]):
        X, y = _design(rng, n, k, common)
        t.append(fn(f"Follow-up 2: random design #{i + 1} (n={n}, k={k})", "partial_slope", X, y, rng.randrange(k), hidden=True, **F2))
    return t
