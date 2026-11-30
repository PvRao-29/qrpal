import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}


def _cov(rng, n):
    vol = [rng.uniform(0.1, 0.4) for _ in range(n)]
    beta = [rng.uniform(0.2, 1.2) for _ in range(n)]
    c = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            rho = 1.0 if i == j else 0.8 * beta[i] * beta[j] / max(beta) ** 2
            c[i][j] = c[j][i] = round(vol[i] * vol[j] * rho, 6)
    return c


def tests():
    rng = random.Random(9702)
    D = [[0.04, 0], [0, 0.09]]
    # pinned by hand: S^-1 e = [1.5, 8/9], sum 43/18, H = 0.09 + 0.64/9
    H1 = 0.09 + 0.0064 / 0.09
    t = [
        fn("Two uncorrelated assets", "tangency", [0.08, 0.10], D, 0.02,
           expected={"weights": [1.5 * 18 / 43, (8 / 9) * 18 / 43], "sharpe": math.sqrt(H1), "max_sharpe": math.sqrt(H1)}, **T),
        # both below cash: S^-1 e = [-0.25, -2/9], the normalised portfolio is long both with Sharpe -sqrt(H)
        fn("Everything earns less than cash", "tangency", [0.01, 0.0], D, 0.02,
           expected={"weights": [0.25 / (0.25 + 2 / 9), (2 / 9) / (0.25 + 2 / 9)], "sharpe": -math.sqrt(0.0025 + 0.04 / 9),
                     "max_sharpe": math.sqrt(0.0025 + 0.04 / 9)}, **T),
        fn("Long-short direction that sums to zero", "tangency", [0.03, 0.01], [[0.04, 0], [0, 0.04]], 0.02,
           expected={"weights": None, "sharpe": None, "max_sharpe": math.sqrt(0.005)}, **T),
        fn("No excess return anywhere", "tangency", [0.05, 0.05], [[0.04, 0.01], [0.01, 0.09]], 0.05, expected=None),
        fn("One asset", "tangency", [0.07], [[0.0625]], 0.01, expected={"weights": [1.0], "sharpe": 0.24, "max_sharpe": 0.24}, **T),
        fn("A repeated asset: not positive definite", "tangency", [0.06, 0.06, 0.09],
           [[0.04, 0.04, 0.01], [0.04, 0.04, 0.01], [0.01, 0.01, 0.09]], 0.0, expected=None),
        fn("Correlated assets: short the weaker one", "tangency", [0.06, 0.05], [[0.04, 0.045], [0.045, 0.0625]], 0.01, **T),
        fn("Zero risk-free rate, three assets", "tangency", [0.05, 0.07, 0.04],
           [[0.04, 0.012, 0.0], [0.012, 0.09, 0.018], [0.0, 0.018, 0.0225]], 0.0, **T),
    ]
    t += [
        fn("Random universe, 6 assets", "tangency", [round(rng.uniform(0.0, 0.12), 4) for _ in range(6)], _cov(rng, 6), 0.02,
           hidden=True, **T),
        fn("Random universe, 10 assets", "tangency", [round(rng.uniform(-0.02, 0.1), 4) for _ in range(10)], _cov(rng, 10), 0.01,
           hidden=True, **T),
        fn("Negative risk-free rate", "tangency", [0.0, -0.002, 0.004], [[0.01, 0.002, 0.001], [0.002, 0.0144, 0.0], [0.001, 0.0, 0.0081]],
           -0.005, hidden=True, **T),
        fn("Everything below cash, 4 assets", "tangency", [0.0, 0.01, -0.01, 0.005], _cov(rng, 4), 0.03, hidden=True, **T),
        fn("Indefinite matrix", "tangency", [0.1, 0.2], [[0.04, 0.1], [0.1, 0.09]], 0.0, hidden=True, expected=None),
    ]
    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: two uncorrelated assets", "cml_allocation", [0.08, 0.10], D, 0.02, 4,
           expected={"risky": [0.375, 2 / 9], "cash": 1 - 0.375 - 2 / 9, "mean": 0.02 + H1 / 4, "vol": math.sqrt(H1) / 4}, **F, **T),
        fn("Follow-up: no excess return: all cash", "cml_allocation", [0.05, 0.05], D, 0.05, 2,
           expected={"risky": [0.0, 0.0], "cash": 1.0, "mean": 0.05, "vol": 0.0}, **F, **T),
        fn("Follow-up: low risk aversion borrows", "cml_allocation", [0.05, 0.07, 0.04],
           [[0.04, 0.012, 0.0], [0.012, 0.09, 0.018], [0.0, 0.018, 0.0225]], 0.01, 1.5, **F, **T),
        fn("Follow-up: not positive definite", "cml_allocation", [0.06, 0.06], [[1, 1], [1, 1]], 0.0, 3, expected=None, **F),
        fn("Follow-up: random universe, 8 assets", "cml_allocation", [round(rng.uniform(0.0, 0.12), 4) for _ in range(8)],
           _cov(rng, 8), 0.02, 5.0, hidden=True, **F, **T),
    ]
    return t
