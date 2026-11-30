import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-11}
T2 = {"rtol": 1e-9, "atol": 1e-12}
C3 = [[0.04, 0.012, 0.035], [0.012, 0.09, 0.0525], [0.035, 0.0525, 0.0625]]


def _cov(rng, n, lo=-0.4, hi=0.9):
    vol = [rng.uniform(0.05, 0.4) for _ in range(n)]
    A = [[rng.uniform(lo, hi) for _ in range(2)] for _ in range(n)]
    spec = [rng.uniform(0.3, 0.7) for _ in range(n)]
    c = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            if i == j:
                rho = 1.0
            else:
                num = sum(A[i][k] * A[j][k] for k in range(2))
                rho = num / ((sum(x * x for x in A[i]) + spec[i] ** 2) * (sum(x * x for x in A[j]) + spec[j] ** 2)) ** 0.5
            c[i][j] = c[j][i] = round(vol[i] * vol[j] * rho, 7)
    return c


def _inv_vol(v):
    s = sum(1 / x for x in v)
    return [(1 / x) / s for x in v]


def tests():
    rng = random.Random(9710)
    V4 = [0.1, 0.15, 0.3, 0.5]
    CC = [[V4[i] * V4[j] * (1.0 if i == j else 0.4) for j in range(4)] for i in range(4)]
    t = [
        # two assets: y = (1/2, 1/2) in correlation space for any rho < 1, so inverse volatility
        fn("Two assets", "max_diversification", [[0.04, 0.006], [0.006, 0.09]], expected=[0.6, 0.4], **T),
        fn("A highly correlated asset is left out", "max_diversification", C3, expected=[0.6, 0.4, 0.0], **T),
        fn("Uncorrelated assets: inverse volatility", "max_diversification",
           [[v * v if i == j else 0.0 for j in range(4)] for i, v in enumerate(V4)], expected=_inv_vol(V4), **T),
        fn("Constant correlation: inverse volatility", "max_diversification", CC, expected=_inv_vol(V4), **T),
        fn("One asset", "max_diversification", [[0.09]], expected=[1.0], **T),
        fn("Negative correlations", "max_diversification", [[0.04, -0.01, 0.006], [-0.01, 0.0225, 0.0045], [0.006, 0.0045, 0.01]], **T),
    ]
    t += [
        fn("Eight assets, mixed correlations", "max_diversification", _cov(rng, 8, -0.6, 0.9), hidden=True, **T),
        fn("Eight assets, strong common factor", "max_diversification", _cov(rng, 8, 0.6, 1.0), hidden=True, **T),
        fn("Six assets", "max_diversification", _cov(rng, 6), hidden=True, **T),
        fn("Five assets, volatilities 1% to 80%", "max_diversification",
           [[a * b * (1.0 if i == j else (0.3 if (i + j) % 2 else 0.6)) for j, b in enumerate([0.01, 0.05, 0.2, 0.4, 0.8])]
            for i, a in enumerate([0.01, 0.05, 0.2, 0.4, 0.8])], hidden=True, **T),
    ]
    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: ratio at the optimum", "diversification_ratio", [0.6, 0.4, 0.0], C3, expected=1 / math.sqrt(0.6), **F, **T2),
        fn("Follow-up: correlations at the optimum", "portfolio_correlations", [0.6, 0.4, 0.0], C3,
           expected=[math.sqrt(0.6), math.sqrt(0.6), 0.7 / math.sqrt(0.6)], **F, **T2),
        fn("Follow-up: one asset has ratio 1", "diversification_ratio", [0.0, 1.0, 0.0], C3, expected=1.0, **F, **T2),
        fn("Follow-up: equal weights", "diversification_ratio", [1 / 3] * 3, C3, **F, **T2),
        fn("Follow-up: a long-short portfolio", "portfolio_correlations", [1.0, -0.5, 0.2], C3, **F, **T2),
        fn("Follow-up: no risk", "diversification_ratio", [1, -1], [[0.04, 0.04], [0.04, 0.04]], expected=None, **F),
        fn("Follow-up: correlations, eight assets", "portfolio_correlations", [round(rng.uniform(0, 1), 3) for _ in range(8)],
           _cov(rng, 8), hidden=True, **F, **T2),
    ]
    return t
