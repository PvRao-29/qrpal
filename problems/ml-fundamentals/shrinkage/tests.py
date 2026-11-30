import random
from engine.spec import fn

T = {"rtol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(97)
    t = [
        fn("The plain sample mean (c = 1)", "shrinkage_mse", 2, 3, 9, 1, expected=1.0, **T),
        fn("Ignore the data (c = 0)", "shrinkage_mse", 2, 3, 9, 0, expected=4.0, **T),
        fn("Best shrinkage factor", "best_shrinkage", 2, 3, 9, expected=0.8, **T),
        fn("MSE at the best factor beats the sample mean", "shrinkage_mse", 2, 3, 9, 0.8, expected=0.8, **T),
        fn("True mean of zero: shrink all the way", "best_shrinkage", 0, 1, 10, expected=0.0, **T),
        fn("A year of daily returns", "best_shrinkage", 0.0005, 0.01, 252, expected=63 / 163, **T),
        fn("Ridge with lam = 0 is least squares", "ridge_mse_orthonormal", [1, 2], 1, 0, expected=2.0, **FU),
        fn("Ridge with lam = 1", "ridge_mse_orthonormal", [1, 2], 1, 1, expected=1.75, **FU),
        fn("Best penalty for two coefficients", "best_lambda", [1, 2], 1, expected=0.4, **FU),
        fn("Ridge MSE at the best penalty", "ridge_mse_orthonormal", [1, 2], 1, 0.4, expected=10 / 7, **FU),
        fn("Best penalty for one coefficient", "best_lambda", [2], 1, expected=0.25, **FU),
        fn("All coefficients zero: no finite penalty is best", "best_lambda", [0, 0], 1, expected=None, tag="Follow-up"),
    ]
    for i in range(2):
        t.append(fn(f"Random MSE #{i + 1}", "shrinkage_mse", round(rng.uniform(-3, 3), 3), round(rng.uniform(0.5, 4), 3),
                    rng.randint(2, 60), round(rng.uniform(0.05, 1.3), 3), hidden=True, **T))
    for i in range(2):
        t.append(fn(f"Random best factor #{i + 1}", "best_shrinkage", round(rng.uniform(-1.5, 1.5), 3), round(rng.uniform(1, 4), 3),
                    rng.randint(2, 30), hidden=True, **T))
    for i in range(2):
        beta = [round(rng.uniform(-2, 2), 2) for _ in range(rng.randint(2, 5))]
        t.append(fn(f"Random ridge MSE #{i + 1}", "ridge_mse_orthonormal", beta, round(rng.uniform(0.3, 2), 3),
                    round(rng.uniform(0.05, 3), 3), hidden=True, **FU))
    for i in range(2):
        beta = [round(rng.uniform(-2, 2), 2) for _ in range(rng.randint(2, 5))]
        t.append(fn(f"Random best penalty #{i + 1}", "best_lambda", beta, round(rng.uniform(0.3, 2), 3), hidden=True, **FU))
    return t
