import math
import random
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-9}
F = {"tag": "Follow-up", **T}

FIVE_X = [[1], [2], [3], [4], [5]]
FIVE_Y = [2, 4, 5, 4, 5]
FACT_X = [[-1, -1], [-1, 1], [1, -1], [1, 1]]
FACT_Y = [1, 2, 4, 9]


def _design(rng, n, k, common=0.0, noise=1.0):
    """n rows of k regressors (sharing a common factor with weight `common`) and a noisy linear response."""
    shift = [rng.uniform(-1, 1) for _ in range(k)]
    beta = [rng.uniform(-2, 2) for _ in range(k + 1)]
    X, y = [], []
    for _ in range(n):
        z = rng.gauss(0, 1)
        row = [round(shift[j] + common * z + math.sqrt(1 - common * common) * rng.gauss(0, 1), 3) for j in range(k)]
        X.append(row)
        y.append(round(beta[0] + sum(b * v for b, v in zip(beta[1:], row)) + rng.gauss(0, noise), 3))
    return X, y


def tests():
    rng = random.Random(52)
    t = [
        fn("One regressor, five points", "ols", FIVE_X, FIVE_Y,
           expected={"beta": [2.2, 0.6], "se": [math.sqrt(0.88), math.sqrt(0.08)],
                     "t": [2.2 / math.sqrt(0.88), 0.6 / math.sqrt(0.08)], "r2": 0.6, "sigma2": 0.8}, **T),
        fn("Orthogonal 2x2 design", "ols", FACT_X, FACT_Y,
           expected={"beta": [4.0, 2.5, 1.5], "se": [1.0, 1.0, 1.0], "t": [4.0, 2.5, 1.5], "r2": 34 / 38, "sigma2": 4.0}, **T),
        fn("Two regressors, eight rows", "ols",
           [[1, 2], [2, 1], [3, 5], [4, 3], [5, 8], [6, 6], [7, 9], [8, 7]], [3.1, 2.8, 6.9, 6.2, 10.8, 10.1, 13.2, 12.6], **T),
        fn("Third column is twice the first minus the second", "ols",
           [[1, 2, 0], [2, 7, -3], [5, 1, 9], [3, 3, 3], [1, 5, -3], [4, 1, 7], [7, 2, 12]], [3, 1, 4, 1, 5, 9, 2], expected=None, **T),
        fn("Constant column duplicates the intercept", "ols", [[1, 3], [2, 3], [4, 3], [7, 3], [8, 3]], [2, 1, 4, 6, 9], expected=None, **T),
        fn("As many rows as coefficients", "ols", [[1, 0], [0, 1], [2, 5]], [1, 2, 4], expected=None, **T),
    ]
    for i, (n, k) in enumerate([(12, 2), (20, 3), (30, 4), (45, 5), (60, 6)]):
        X, y = _design(rng, n, k, noise=rng.uniform(0.5, 2.0))
        t.append(fn(f"Random design #{i + 1} (n={n}, k={k})", "ols", X, y, hidden=True, **T))
    X, y = _design(rng, 40, 3, common=0.9)
    t.append(fn("Strongly correlated regressors", "ols", X, y, hidden=True, **T))
    X = []
    for _ in range(15):
        a, b, c = rng.randint(-5, 5), rng.randint(-5, 5), rng.randint(-5, 5)
        X.append([a, b, 2 * a - b, c])
    t.append(fn("One column is a combination of two others", "ols", X, [rng.randint(-9, 9) for _ in range(15)], hidden=True, **T))

    t += [
        fn("Follow-up: five points, at the mean of x", "prediction_se", FIVE_X, FIVE_Y, [3],
           expected=[0.4, math.sqrt(0.96)], **F),
        fn("Follow-up: five points, at the edge", "prediction_se", FIVE_X, FIVE_Y, [5],
           expected=[math.sqrt(0.48), math.sqrt(1.28)], **F),
        fn("Follow-up: 2x2 design, at the centre", "prediction_se", FACT_X, FACT_Y, [0, 0],
           expected=[1.0, math.sqrt(5.0)], **F),
        fn("Follow-up: 2x2 design, at a corner", "prediction_se", FACT_X, FACT_Y, [1, 1],
           expected=[math.sqrt(3.0), math.sqrt(7.0)], **F),
        fn("Follow-up: repeated column", "prediction_se", [[1, 1], [2, 2], [3, 3], [5, 5], [8, 8]], [1, 3, 2, 5, 4], [1, 1],
           expected=None, **F),
    ]
    for i, (n, k) in enumerate([(25, 2), (50, 5)]):
        X, y = _design(rng, n, k, common=0.5)
        x0 = [round(rng.uniform(-3, 3), 2) for _ in range(k)]
        t.append(fn(f"Follow-up: random design #{i + 1} (n={n}, k={k})", "prediction_se", X, y, x0, hidden=True, **F))
    return t
