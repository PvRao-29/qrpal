import math
import random
from engine.spec import fn

T = {"rtol": 1e-8, "atol": 1e-12}


def _cov(rng, n, lo=-0.3, hi=0.9):
    vol = [rng.uniform(0.05, 0.4) for _ in range(n)]
    A = [[rng.uniform(lo, hi) for _ in range(2)] for _ in range(n)]
    spec = [rng.uniform(0.2, 0.7) for _ in range(n)]
    c = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            if i == j:
                rho = 1.0
            else:
                num = sum(A[i][k] * A[j][k] for k in range(2))
                rho = num / math.sqrt((sum(x * x for x in A[i]) + spec[i] ** 2) * (sum(x * x for x in A[j]) + spec[j] ** 2))
            c[i][j] = c[j][i] = round(vol[i] * vol[j] * rho, 7)
    return c


def _const_corr(vols, rho):
    n = len(vols)
    return [[vols[i] * vols[j] * (1.0 if i == j else rho) for j in range(n)] for i in range(n)]


def _inv_vol(vols):
    s = sum(1 / v for v in vols)
    return [(1 / v) / s for v in vols]


def tests():
    rng = random.Random(9705)
    C3 = [[0.04, 0.012, 0.0], [0.012, 0.09, 0.018], [0.0, 0.018, 0.0225]]
    V4 = [0.1, 0.2, 0.25, 0.4]
    t = [
        # two assets: the equations force w1 s1 = w2 s2 whatever the correlation
        fn("Two assets: inverse volatility", "equal_risk_contribution", [[0.04, 0.006], [0.006, 0.09]], expected=[0.6, 0.4], **T),
        fn("Two assets, negative correlation", "equal_risk_contribution", [[0.01, -0.012], [-0.012, 0.16]],
           expected=_inv_vol([0.1, 0.4]), **T),
        fn("Diagonal covariance", "equal_risk_contribution", [[v * v if i == j else 0.0 for j in range(4)] for i, v in enumerate(V4)],
           expected=_inv_vol(V4), **T),
        # constant correlation: by symmetry of the equations, inverse volatility again
        fn("Constant correlation 0.6", "equal_risk_contribution", _const_corr(V4, 0.6), expected=_inv_vol(V4), **T),
        fn("Three correlated assets", "equal_risk_contribution", C3, **T),
        fn("One asset", "equal_risk_contribution", [[0.09]], expected=[1.0], **T),
        fn("A copied asset", "equal_risk_contribution", [[0.04, 0.04, 0.01], [0.04, 0.04, 0.01], [0.01, 0.01, 0.09]], **T),
    ]
    t += [
        fn("Eight assets with negative correlations", "equal_risk_contribution", _cov(rng, 8, -0.8, 0.8), hidden=True, **T),
        fn("Twelve assets", "equal_risk_contribution", _cov(rng, 12), hidden=True, **T),
        fn("Correlation 0.999 between two of three", "equal_risk_contribution",
           [[0.04, 0.03996, 0.006], [0.03996, 0.04, 0.006], [0.006, 0.006, 0.0225]], hidden=True, **T),
        fn("Volatilities from 1% to 80%", "equal_risk_contribution", _const_corr([0.01, 0.05, 0.3, 0.8], -0.2), hidden=True,
           expected=_inv_vol([0.01, 0.05, 0.3, 0.8]), **T),
        fn("Six assets, strong common factor", "equal_risk_contribution", _cov(rng, 6, 0.6, 1.0), hidden=True, **T),
    ]
    F = {"tag": "Follow-up"}
    t += [
        # diagonal: w_i^2 s_i^2 proportional to b_i, so w_i proportional to sqrt(b_i) / s_i
        fn("Follow-up: diagonal, budgets 80/20", "risk_budget_weights", [[0.04, 0], [0, 0.09]], [0.8, 0.2], expected=[0.75, 0.25], **F, **T),
        fn("Follow-up: equal budgets are risk parity", "risk_budget_weights", C3, [2, 2, 2], **F, **T),
        fn("Follow-up: unequal budgets, three assets", "risk_budget_weights", C3, [0.5, 0.3, 0.2], **F, **T),
        fn("Follow-up: unnormalised budgets", "risk_budget_weights", C3, [5, 3, 2], **F, **T),
        fn("Follow-up: a tiny budget", "risk_budget_weights", _cov(rng, 5), [0.0001, 0.2, 0.3, 0.2, 0.2999], hidden=True, **F, **T),
        fn("Follow-up: random budgets, ten assets", "risk_budget_weights", _cov(rng, 10),
           [round(rng.uniform(0.5, 3), 3) for _ in range(10)], hidden=True, **F, **T),
    ]
    return t
