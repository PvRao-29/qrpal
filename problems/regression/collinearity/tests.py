import math
import random
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-12}

FACT_X = [[-1, -1], [-1, 1], [1, -1], [1, 1]]
PAIR_X = [[-2, -1], [-1, -1], [0, 0], [1, 1], [2, 1]]                      # squared correlation 0.9
CUBE = [(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
SUM_X = [[a, b, a + b + c] for a, b, c in CUBE]                            # third column = a + b + an orthogonal c


def _design(rng, n, k, common):
    shift = [rng.uniform(-2, 2) for _ in range(k)]
    X = []
    for _ in range(n):
        z = rng.gauss(0, 1)
        X.append([round(shift[j] + common * z + math.sqrt(1 - common * common) * rng.gauss(0, 1), 3) for j in range(k)])
    return X


def tests():
    rng = random.Random(56)
    t = [
        fn("Orthogonal columns", "vif", FACT_X, expected=[1.0, 1.0], **T),
        fn("A single column", "vif", [[1], [2], [4]], expected=[1.0], **T),
        fn("Two columns, squared correlation 0.9", "vif", PAIR_X, expected=[10.0, 10.0], **T),
        fn("Third column is the first two plus an orthogonal piece", "vif", SUM_X, expected=[2.0, 2.0, 3.0], **T),
        fn("Third column is exactly the sum of the first two", "vif", [[1, 2, 3], [2, 0, 2], [0, 1, 1], [3, 3, 6], [1, 5, 6], [4, 1, 5]], expected=None, **T),
        fn("A constant column", "vif", [[1, 7], [2, 7], [4, 7], [8, 7]], expected=None, **T),
        fn("Too few rows", "vif", [[1, 0, 2], [0, 1, 5], [3, 1, 1]], expected=None, **T),
    ]
    for i, (n, k, common) in enumerate([(20, 3, 0.5), (40, 5, 0.8), (60, 6, 0.3)]):
        t.append(fn(f"Random design #{i + 1} (n={n}, k={k})", "vif", _design(rng, n, k, common), hidden=True, **T))
    X = []
    for _ in range(12):
        a, b, c = rng.randint(-5, 5), rng.randint(-5, 5), rng.randint(-5, 5)
        X.append([a, b, c, a - 2 * b + 3])
    t.append(fn("A column is a combination of two others plus a constant", "vif", X, hidden=True, **T))
    t += [
        fn("Follow-up: correlation 0.6", "se_inflation", 0.6, expected=1.25, **F),
        fn("Follow-up: correlation -0.8", "se_inflation", -0.8, expected=5 / 3, **F),
        fn("Follow-up: uncorrelated regressors", "se_inflation", 0.0, expected=1.0, **F),
        fn("Follow-up: perfectly correlated regressors", "se_inflation", 1.0, expected=None, **F),
        fn("Follow-up: estimates move against each other", "coef_correlation", 0.6, expected=-0.6, **F),
        fn("Follow-up: negatively correlated regressors", "coef_correlation", -0.9, expected=0.9, **F),
    ]
    for i in range(2):
        t.append(fn(f"Follow-up: random correlation #{i + 1}", "se_inflation", round(rng.uniform(-0.99, 0.99), 3), hidden=True, **F))
    t.append(fn("Follow-up: random correlation #3", "coef_correlation", round(rng.uniform(-0.99, 0.99), 3), hidden=True, **F))
    return t
