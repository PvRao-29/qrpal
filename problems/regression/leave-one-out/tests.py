import math
import random
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-9}
F = {"tag": "Follow-up", **T}

FIVE_X = [[1], [2], [3], [4], [5]]
FIVE_Y = [2, 4, 5, 4, 5]
FACT_X = [[-1, -1], [-1, 1], [1, -1], [1, 1]]
FACT_Y = [1, 2, 4, 9]
LEVER_X = [[0.5], [1.0], [1.5], [2.0], [2.5], [3.0], [3.5], [12.0]]      # the last point sits far from the rest
LEVER_Y = [1.1, 1.9, 3.2, 3.8, 5.1, 6.2, 6.8, 9.0]


def _design(rng, n, k, noise=1.0, common=0.3, intercept=True):
    """n rows of k correlated regressors and a noisy linear response."""
    shift = [rng.uniform(-1, 1) if intercept else 0.0 for _ in range(k)]
    beta = [rng.uniform(-2, 2) for _ in range(k + 1)]
    if not intercept:
        beta[0] = 0.0
    X, y = [], []
    for _ in range(n):
        z = rng.gauss(0, 1)
        row = [round(shift[j] + common * z + math.sqrt(1 - common * common) * rng.gauss(0, 1), 3) for j in range(k)]
        X.append(row)
        y.append(round(beta[0] + sum(b * v for b, v in zip(beta[1:], row)) + rng.gauss(0, noise), 3))
    return X, y


def tests():
    rng = random.Random(64)
    t = [
        fn("Three points", "loocv_mse", [[0], [1], [2]], [0, 1, 0], expected=3.0, **T),
        fn("Five points", "loocv_mse", FIVE_X, FIVE_Y, expected=(4 + 36 / 49 + 25 / 16 + 36 / 49 + 1 / 4) / 5, **T),
        fn("Orthogonal 2x2 design: every leverage is 3/4", "loocv_mse", FACT_X, FACT_Y, expected=16.0, **T),
        fn("One point far from the rest", "loocv_mse", LEVER_X, LEVER_Y, **T),
        fn("Only one row has a non-zero x", "loocv_mse", [[0], [0], [0], [5]], [1, 2, 3, 10], expected=None, **T),
        fn("Two points", "loocv_mse", [[1], [3]], [2, 8], expected=None, **T),
        fn("A dummy variable for a single day", "loocv_mse",
           [[1.2, 0], [0.7, 0], [-0.3, 1], [2.1, 0], [0.4, 0], [-1.5, 0]], [2.0, 1.1, 5.0, 3.2, 0.9, -1.4], expected=None, **T),
    ]
    X, y = _design(rng, 12, 2)
    t.append(fn("Twelve rows, two regressors", "loocv_mse", X, y, **T))
    for i, (n, k) in enumerate([(30, 2), (80, 4), (200, 5)]):
        X, y = _design(rng, n, k, noise=rng.uniform(0.5, 2.0))
        t.append(fn(f"Random design #{i + 1} (n={n}, k={k})", "loocv_mse", X, y, hidden=True, **T))
    X, y = _design(rng, 25, 3)
    for i, row in enumerate(X):
        row.append(1 if i == 17 else 0)
    t.append(fn("Random design with a one-row dummy", "loocv_mse", X, y, hidden=True, **T))
    big = _design(rng, 12000, 4, noise=1.5)

    t += [
        fn("Follow-up: one column, penalty 1", "loocv_ridge", [[1], [2], [3]], [2, 4, 6], 1.0,
           expected=(1 / 49 + 16 / 121 + 1) / 3, **F),
        fn("Follow-up: no penalty is OLS through the origin", "loocv_ridge", [[1], [2], [3]], [2, 4, 5], 0.0,
           expected=(9 / 169 + 9 / 25 + 1) / 3, **F),
        fn("Follow-up: a huge penalty predicts zero", "loocv_ridge", [[1, 2], [3, -1], [0, 2], [-2, 1]], [3, -4, 12, 0], 1e13,
           expected=42.25, **F),
        fn("Follow-up: one row owns a column, no penalty", "loocv_ridge", [[1, 0], [2, 0], [3, 0], [0, 4]], [1, 3, 2, 5], 0.0,
           expected=None, **F),
        fn("Follow-up: one row owns a column, penalty 2", "loocv_ridge", [[1, 0], [2, 0], [3, 0], [0, 4]], [1, 3, 2, 5], 2.0, **F),
    ]
    X, y = _design(rng, 10, 2, intercept=False)
    t.append(fn("Follow-up: ten rows, two columns, penalty 2.5", "loocv_ridge", X, y, 2.5, **F))
    X, y = _design(rng, 6, 8, intercept=False)
    t.append(fn("Follow-up: more columns than rows", "loocv_ridge", X, y, 1.5, **F))
    for i, (n, k, lam) in enumerate([(40, 3, 0.7), (120, 5, 10.0), (60, 4, 0.0)]):
        X, y = _design(rng, n, k, noise=rng.uniform(0.5, 2.0), intercept=False)
        t.append(fn(f"Follow-up: random design #{i + 1} (n={n}, k={k}, lam={lam:g})", "loocv_ridge", X, y, lam, hidden=True, **F))
    # the two large tests go last, so a solution that is correct but too slow still sees every small test pass
    t.append(fn("Large sample (n=12000, k=4)", "loocv_mse", big[0], big[1], hidden=True, **T))
    X, y = _design(rng, 6000, 4, noise=1.5, intercept=False)
    t.append(fn("Follow-up: large sample (n=6000, k=4, lam=5)", "loocv_ridge", X, y, 5.0, hidden=True, **F))
    return t


def scale(n):
    rng = random.Random(n)
    X, y = _design(rng, n, 3)
    return fn(f"n={n}", "loocv_mse", X, y)


SCALE = {"sizes": [250, 500, 1000, 2000, 4000, 8000], "label": "n = number of rows (3 regressors)", "per_op": False}
