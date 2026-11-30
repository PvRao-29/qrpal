import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
MU2, S2 = [0.08, 0.10], [[0.04, 0], [0, 0.09]]
MU3, S3 = [0.05, 0.07, 0.04], [[0.04, 0.012, 0.0], [0.012, 0.09, 0.018], [0.0, 0.018, 0.0225]]


def _cov(rng, n):
    vol = [rng.uniform(0.1, 0.4) for _ in range(n)]
    load = [rng.uniform(-0.3, 0.9) for _ in range(n)]
    c = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i, n):
            rho = 1.0 if i == j else 0.9 * load[i] * load[j]
            c[i][j] = c[j][i] = round(vol[i] * vol[j] * rho, 6)
    return c


def tests():
    rng = random.Random(9703)
    C8 = _cov(rng, 8)
    NEAR = [round(0.05 + rng.uniform(-1, 1) * 2e-6, 9) for _ in range(5)]     # means agree to ~5 digits
    C5 = _cov(rng, 5)
    t = [
        # by hand: a = 325/9, b = 28/9, c = 2.44/9, d = 1/9
        fn("Constants: two uncorrelated assets", "frontier_constants", MU2, S2, expected=[325 / 9, 28 / 9, 2.44 / 9, 1 / 9], **T),
        fn("Line: two uncorrelated assets", "frontier_line", MU2, S2, expected={"g": [5.0, -4.0], "h": [-50.0, 50.0]}, **T),
        fn("Variance: halfway between the two assets", "frontier_variance", MU2, S2, 0.09, expected=0.0325, **T),
        fn("Variance at the vertex is 1/a", "frontier_variance", MU2, S2, 28 / 325, expected=9 / 325, **T),
        fn("Constants: three correlated assets", "frontier_constants", MU3, S3, **T),
        fn("Line: three correlated assets", "frontier_line", MU3, S3, **T),
        fn("Variance: a target above every mean (shorting)", "frontier_variance", MU3, S3, 0.12, **T),
        fn("Constant means: no frontier", "frontier_line", [0.05, 0.05, 0.05], S3, expected=None),
        fn("Constants with constant means: d = 0", "frontier_constants", [0.06, 0.06], [[0.04, 0], [0, 0.04]],
           expected=[50.0, 3.0, 0.18, 0.0], **T),
        fn("Not positive definite", "frontier_variance", [0.05, 0.07], [[0.04, 0.04], [0.04, 0.04]], 0.06, expected=None),
    ]
    t += [
        fn("Line: random 8 assets", "frontier_line", [round(rng.uniform(0.0, 0.12), 4) for _ in range(8)], C8, hidden=True, **T),
        fn("Variance: random 8 assets", "frontier_variance", [round(rng.uniform(0.0, 0.12), 4) for _ in range(8)], C8, 0.07,
           hidden=True, **T),
        fn("Constants: nearly equal means", "frontier_constants", NEAR, C5, hidden=True, rtol=1e-9, atol=1e-20),
        fn("Line: nearly equal means", "frontier_line", NEAR, C5, hidden=True, **T),
        fn("Variance: nearly equal means", "frontier_variance", NEAR, C5, 0.05, hidden=True, **T),
        fn("One asset: constant means", "frontier_variance", [0.07], [[0.04]], 0.07, hidden=True, expected=None),
        fn("Constants: one asset", "frontier_constants", [0.07], [[0.04]], hidden=True, expected=[25.0, 1.75, 0.1225, 0.0], **T),
    ]
    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: the two assets are uncorrelated", "frontier_covariance", MU2, S2, 0.08, 0.10, expected=0.0, **F, **T),
        fn("Follow-up: zero-beta partner of asset 2", "zero_beta_mean", MU2, S2, 0.10, expected=0.08, **F, **T),
        fn("Follow-up: covariance with itself is the variance", "frontier_covariance", MU3, S3, 0.06, 0.06, **F, **T),
        fn("Follow-up: covariance, three assets", "frontier_covariance", MU3, S3, 0.03, 0.09, **F, **T),
        fn("Follow-up: zero-beta below the vertex", "zero_beta_mean", MU3, S3, 0.08, **F, **T),
        fn("Follow-up: the vertex has no zero-beta partner", "zero_beta_mean", MU2, S2, 28 / 325, expected=None, **F),
        fn("Follow-up: zero-beta, random 8 assets", "zero_beta_mean", [round(rng.uniform(0.0, 0.12), 4) for _ in range(8)], C8,
           0.11, hidden=True, **F, **T),
        fn("Follow-up: covariance, nearly equal means", "frontier_covariance", NEAR, C5, 0.04999, 0.05002, hidden=True, **F, **T),
    ]
    return t
