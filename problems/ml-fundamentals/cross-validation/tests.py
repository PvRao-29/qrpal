import random
from engine.spec import fn

T = {"rtol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-9}

X1 = [[1], [2], [3], [4]]
Y1 = [2, 4, 3, 4]
ONES = [[1], [1], [1], [1], [1]]
PLANE = [[1, 0], [0, 1], [1, 1], [2, 1], [1, 2], [2, 2]]
GRID = [round(0.1 * 1.5 ** i, 4) for i in range(20)]        # 0.1, 0.15, 0.225, ... , 221.68: a fine geometric grid


def _data(rng, n, p, signal, noise):
    """A weak linear signal plus noise: the regime where the amount of shrinkage matters."""
    X = [[round(rng.gauss(0, 1), 2) for _ in range(p)] for _ in range(n)]
    beta = [signal * rng.uniform(-1, 1) for _ in range(p)]
    y = [round(sum(a * b for a, b in zip(row, beta)) + rng.gauss(0, noise), 2) for row in X]
    return X, y


def tests():
    rng = random.Random(149)
    t = [
        fn("Folds: 10 rows in 3 folds", "kfold_indices", 10, 3, expected=[[0, 4], [4, 7], [7, 10]]),
        fn("Folds: an even split", "kfold_indices", 6, 3, expected=[[0, 2], [2, 4], [4, 6]]),
        fn("Folds: leave-one-out", "kfold_indices", 5, 5, expected=[[0, 1], [1, 2], [2, 3], [3, 4], [4, 5]]),
        fn("Folds: 7 rows in 2 folds", "kfold_indices", 7, 2, expected=[[0, 4], [4, 7]]),
        fn("CV error: no penalty", "cv_mse_ridge", X1, Y1, 0, 2, expected=7.5, **T),
        fn("CV error: lam = 5", "cv_mse_ridge", X1, Y1, 5, 2, expected=245 / 144, **T),
        fn("CV error: lam = 25", "cv_mse_ridge", X1, Y1, 25, 2, expected=805 / 144, **T),
        fn("CV error: folds of unequal size count equally", "cv_mse_ridge", ONES, [1, 2, 3, 4, 5], 1, 2, expected=131 / 24, **T),
        fn("CV error: leave-one-out for a mean", "cv_mse_ridge", [[1], [1], [1]], [0, 3, 6], 0, 3, expected=13.5, **T),
        fn("CV error: two features, three folds", "cv_mse_ridge", PLANE, [1, 2, 2, 4, 3, 5], 0.5, 3, **T),
        fn("Best penalty in the example", "best_lambda", X1, Y1, [0, 5, 10, 25], 2, expected=5, **FU),
        fn("Best penalty: candidates in any order", "best_lambda", X1, Y1, [25, 10, 0, 5], 2, expected=5, **FU),
        fn("Best penalty: an exact tie goes to the larger", "best_lambda", X1, [0, 0, 0, 0], [3, 0.5, 8, 1], 2, expected=8, **FU),
        fn("One-standard-error rule in the example", "one_se_lambda", X1, Y1, [0, 5, 10, 25], 2, expected=10, **FU),
        fn("One-standard-error rule: a single candidate", "one_se_lambda", X1, Y1, [5], 2, expected=5, **FU),
    ]
    for n, k in [(23, 5), (40, 7), (9, 9)]:
        t.append(fn(f"Folds: {n} rows in {k} folds", "kfold_indices", n, k, hidden=True))
    for i, (n, p, k, lam) in enumerate([(14, 2, 3, 0.7), (25, 3, 4, 3.5), (33, 4, 5, 0.0), (11, 1, 11, 2.0), (37, 4, 10, 12.0)]):
        X, y = _data(rng, n, p, 0.6, 1.0)
        t.append(fn(f"CV error: random data #{i + 1} (n = {n}, k = {k})", "cv_mse_ridge", X, y, lam, k, hidden=True, **T))
    # Seeds chosen (offline) so that the best penalty is inside the grid, the one-standard-error choice differs
    # from it, and near-miss versions of the rule (no sqrt(k), population sd) pick a different candidate.
    for i, (seed, n, p, k, signal) in enumerate([(149, 24, 3, 4, 1.5), (70, 18, 2, 3, 2.0), (32, 30, 3, 5, 1.5)]):
        X, y = _data(random.Random(seed), n, p, signal, 1.0)
        t.append(fn(f"Best penalty: random data #{i + 1}", "best_lambda", X, y, GRID, k, hidden=True, **FU))
        t.append(fn(f"One-standard-error rule: random data #{i + 1}", "one_se_lambda", X, y, GRID, k, hidden=True, **FU))
    X, _ = _data(rng, 12, 2, 1.0, 1.0)
    t.append(fn("Best penalty: all-zero targets tie everywhere", "best_lambda", X, [0] * 12, [2, 0.5, 9, 4], 3, expected=9, hidden=True, **FU))
    t.append(fn("One-standard-error rule: all-zero targets", "one_se_lambda", X, [0] * 12, [2, 0.5, 9, 4], 3, expected=9, hidden=True, **FU))
    return t
