import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}


def _cov(rng, n, scale=1.0):
    """A random covariance: one market factor plus specific risk, rounded to 6 decimals (symmetric)."""
    vol = [rng.uniform(0.1, 0.5) * scale for _ in range(n)]
    beta = [rng.uniform(-0.2, 1.2) for _ in range(n)]
    spec = [rng.uniform(0.2, 0.8) for _ in range(n)]
    c = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            rho = 1.0 if i == j else beta[i] * beta[j] / ((beta[i] ** 2 + spec[i] ** 2) * (beta[j] ** 2 + spec[j] ** 2)) ** 0.5
            c[i][j] = c[j][i] = round(vol[i] * vol[j] * rho, 6)
    return c


def tests():
    rng = random.Random(9701)
    D = [[0.01, 0], [0, 0.04]]
    R3 = [[0.09, 0.045, 0.045], [0.045, 0.09, 0.045], [0.045, 0.045, 0.09]]      # vol 0.3, correlation 0.5
    # identical assets 0 and 1, asset 2 different
    ID = [[0.04, 0.04, 0.01], [0.04, 0.04, 0.01], [0.01, 0.01, 0.09]]
    t = [
        fn("Two uncorrelated assets", "risk_contributions", [0.6, 0.4], D,
           expected={"vol": 0.1, "marginal": [0.06, 0.16], "component": [0.036, 0.064], "percent": [0.36, 0.64]}, **T),
        fn("One asset", "risk_contributions", [2], [[0.04]],
           expected={"vol": 0.4, "marginal": [0.2], "component": [0.4], "percent": [1.0]}, **T),
        # symmetric assets, equal weights: each carries a third; vol = 0.3 sqrt((1 + 2 * 0.5) / 3)
        fn("Equal weights, symmetric assets", "risk_contributions", [1 / 3, 1 / 3, 1 / 3], R3,
           expected={"vol": 0.3 * (2 / 3) ** 0.5, "marginal": [0.3 * (2 / 3) ** 0.5] * 3,
                     "component": [0.1 * (2 / 3) ** 0.5] * 3, "percent": [1 / 3] * 3}, **T),
        fn("A hedge has a negative contribution", "risk_contributions", [1.0, -0.5], [[0.04, 0.03], [0.03, 0.0625]], **T),
        fn("Long and short the same asset: no risk", "risk_contributions", [1, -1], [[1, 1], [1, 1]], expected=None),
        fn("All weights zero", "risk_contributions", [0, 0, 0], R3, expected=None),
        fn("Leverage does not change percentages", "risk_contributions", [3.0, 1.2], [[0.01, 0], [0, 0.04]], **T),
        fn("Singular covariance, still some risk", "risk_contributions", [0.5, 0.2, 0.3], ID, **T),
    ]
    t += [
        fn("Random book, 8 assets", "risk_contributions", [round(rng.uniform(-1, 1), 3) for _ in range(8)], _cov(rng, 8),
           hidden=True, **T),
        fn("Random long-only book, 30 assets", "risk_contributions", [round(rng.uniform(0, 0.1), 4) for _ in range(30)],
           _cov(rng, 30), hidden=True, **T),
        fn("Tiny volatilities", "risk_contributions", [0.3, 0.7, -0.2], _cov(rng, 3, 1e-4), hidden=True, **T),
        fn("Identical assets hedged, plus a third", "risk_contributions", [1, -1, 0.5], ID, hidden=True, **T),
        fn("Hedged pair with nothing else", "risk_contributions", [2, -2, 0], ID, hidden=True, expected=None),
    ]
    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: two uncorrelated assets", "incremental_risk", [0.6, 0.4], D, expected=[0.02, 0.04], **F, **T),
        fn("Follow-up: one asset", "incremental_risk", [2], [[0.04]], expected=[0.4], **F, **T),
        # removing either leg of the hedge leaves sqrt(0.04) = 0.2 of risk: incremental 0 - 0.2
        fn("Follow-up: closing one leg of a hedge adds risk", "incremental_risk", [1, -1], [[0.04, 0.04], [0.04, 0.04]],
           expected=[-0.2, -0.2], **F, **T),
        fn("Follow-up: a zero weight", "incremental_risk", [0.5, 0.0, 0.5], R3, **F, **T),
        fn("Follow-up: what is left is a perfect hedge", "incremental_risk", [1, -1, 0.5], ID, **F, **T),
        fn("Follow-up: random book, 10 assets", "incremental_risk", [round(rng.uniform(-1, 1), 3) for _ in range(10)],
           _cov(rng, 10), hidden=True, **F, **T),
        fn("Follow-up: random long-only book, 25 assets", "incremental_risk",
           [round(rng.uniform(0, 0.1), 4) for _ in range(25)], _cov(rng, 25), hidden=True, **F, **T),
    ]
    return t
