import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}
FT = {"tag": "Follow-up", "rtol": 1e-9}


def _corr(rng, m, k=2):
    """A valid correlation matrix from a k-factor model, rounded to 4 decimals."""
    load = [[rng.uniform(-1, 1) for _ in range(k)] for _ in range(m)]
    spec = [rng.uniform(0.3, 1.0) for _ in range(m)]
    cov = [[sum(a * b for a, b in zip(load[i], load[j])) + (spec[i] if i == j else 0.0) for j in range(m)] for i in range(m)]
    c = [[1.0 if i == j else round(cov[i][j] / math.sqrt(cov[i][i] * cov[j][j]), 4) + 0.0 for j in range(m)] for i in range(m)]
    return [[c[min(i, j)][max(i, j)] for j in range(m)] for i in range(m)]


def tests():
    rng = random.Random(67)
    t = [
        # 0.0036 + 0.0064 + 0.0048
        fn("Two assets, correlation 0.5", "portfolio_vol", [0.6, 0.4], [0.1, 0.2], [[1, 0.5], [0.5, 1]],
           expected=math.sqrt(0.0148), **T),
        fn("Long-short pair, perfectly correlated: no risk left", "portfolio_vol", [1.0, -1.0], [0.25, 0.25],
           [[1, 1], [1, 1]], expected=0.0, rtol=1e-9, atol=1e-7),
        fn("Four uncorrelated strategies", "equal_weight_variance", 1.0, 0.0, 4, expected=0.25, **T),
        fn("Four strategies, correlation 0.5", "equal_weight_variance", 1.0, 0.5, 4, expected=0.625, **T),
        fn("A huge number of strategies: the floor is rho * var", "equal_weight_variance", 2.0, 0.3, 10 ** 12,
           expected=0.6, **T),
    ]
    for i, m in enumerate([4, 12]):
        w = [round(rng.uniform(-0.5, 1.0), 3) for _ in range(m)]
        s = [round(rng.uniform(0.05, 0.4), 3) for _ in range(m)]
        t.append(fn(f"Random portfolio #{i + 1}", "portfolio_vol", w, s, _corr(rng, m), hidden=True, **T))
    for i in range(2):
        n = rng.randint(2, 60)
        rho = round(rng.uniform(-1 / (n - 1) + 0.01, 0.9), 3)
        t.append(fn(f"Random equal-weight book #{i + 1}", "equal_weight_variance", round(rng.uniform(0.01, 4.0), 3), rho, n,
                    hidden=True, **T))

    t += [
        fn("Follow-up: four uncorrelated strategies double the Sharpe", "combined_sharpe", 1.0, 0.0, 4, expected=2.0, **FT),
        fn("Follow-up: two strategies, correlation 0.5", "combined_sharpe", 1.0, 0.5, 2, expected=math.sqrt(4 / 3), **FT),
        fn("Follow-up: the Sharpe ceiling is sharpe / sqrt(rho)", "combined_sharpe", 1.0, 0.25, 10 ** 12, expected=2.0, **FT),
        fn("Follow-up: within 3% of the floor at rho 0.5", "strategies_needed", 0.5, 0.03, expected=34, **F),
        fn("Follow-up: perfectly correlated", "strategies_needed", 1.0, 0.05, expected=1, **F),
        fn("Follow-up: uncorrelated strategies have no floor", "strategies_needed", 0.0, 0.05, expected=None, **F),
        fn("Follow-up: equal vols split evenly", "min_var_weight", 1.0, 1.0, 0.5, expected=0.5, **FT),
        fn("Follow-up: uncorrelated, inverse-variance weights", "min_var_weight", 1.0, 2.0, 0.0, expected=0.8, **FT),
        # (0.04 - 0.016) / (0.01 + 0.04 - 0.032) = 4/3: above rho = s1 / s2 the volatile asset is shorted
        fn("Follow-up: high correlation shorts the volatile asset", "min_var_weight", 0.1, 0.2, 0.8, expected=4 / 3, **FT),
        fn("Follow-up: identical assets", "min_var_weight", 0.2, 0.2, 1.0, expected=None, **F),
    ]
    for i in range(2):
        n = rng.randint(2, 200)
        t.append(fn(f"Follow-up: random combined Sharpe #{i + 1}", "combined_sharpe", round(rng.uniform(0.3, 2.5), 3),
                    round(rng.uniform(0.0, 0.8), 3), n, hidden=True, **FT))
    for i, (rho, target) in enumerate([(0.137, 0.05), (0.031, 0.021), (0.85, 0.4)]):
        t.append(fn(f"Follow-up: random floor distance #{i + 1}", "strategies_needed", rho, target, hidden=True, **F))
    for i, rho in enumerate([-0.35, 0.93]):
        t.append(fn(f"Follow-up: random two-asset minimum #{i + 1}", "min_var_weight", round(rng.uniform(0.05, 0.5), 3),
                    round(rng.uniform(0.05, 0.5), 3), rho, hidden=True, **FT))
    return t
