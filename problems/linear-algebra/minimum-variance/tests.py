import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}


def _cov(rng, n):
    """Volatilities between 10% and 40%, correlations from one common factor: cov_ij = s_i s_j l_i l_j off the
    diagonal and s_i^2 on it, rounded to 4 decimals. Positive definite with room to spare."""
    vol = [round(rng.uniform(0.1, 0.4), 2) for _ in range(n)]
    load = [rng.uniform(0.3, 0.8) for _ in range(n)]
    return [[round(vol[i] * vol[j] * (1.0 if i == j else load[i] * load[j]), 4) for j in range(n)] for i in range(n)]


def _mu(rng, n):
    return [round(rng.uniform(0.02, 0.12), 3) for _ in range(n)]


def _equi(n, rho):
    return [[1.0 if i == j else rho for j in range(n)] for i in range(n)]


def _two_factor(rng, n):
    """B B' for an n x 2 integer B: positive semidefinite of rank 2, so singular for n > 2."""
    B = [[rng.randint(-3, 3) for _ in range(2)] for _ in range(n)]
    return [[sum(a * b for a, b in zip(B[i], B[j])) for j in range(n)] for i in range(n)]


def tests():
    rng = random.Random(5150)
    F = {"tag": "Follow-up"}
    I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    two = [[0.04, 0.006], [0.006, 0.09]]                   # vols 20% and 30%, correlation 0.1
    bad = [[0.04, 0.036, -0.036], [0.036, 0.04, 0.036], [-0.036, 0.036, 0.04]]     # correlations 0.9, 0.9, -0.9
    t = [
        fn("Uncorrelated: inverse-variance weights", "min_variance_weights", [[1, 0], [0, 4]], expected=[0.8, 0.2], **T),
        fn("Three uncorrelated assets", "min_variance_weights", [[1, 0, 0], [0, 2, 0], [0, 0, 4]], expected=[4 / 7, 2 / 7, 1 / 7], **T),
        fn("Two assets, vols 20% and 30%, correlation 0.1", "min_variance_weights", two, expected=[0.084 / 0.118, 0.034 / 0.118], **T),
        fn("High correlation: short the riskier asset", "min_variance_weights", [[1, 1.8], [1.8, 4]], expected=[2.2 / 1.4, -0.8 / 1.4], **T),
        fn("Equal variances, equal correlations: equal weights", "min_variance_weights", _equi(4, 0.3), expected=[0.25] * 4, **T),
        fn("A chain of three", "min_variance_weights", [[2, 1, 0], [1, 2, 1], [0, 1, 2]], expected=[0.5, 0.0, 0.5], **T),
        fn("One asset", "min_variance_weights", [[0.09]], expected=[1.0], **T),
        fn("Perfectly correlated: not positive definite", "min_variance_weights", [[1, 1], [1, 1]], expected=None),
        fn("Not a covariance matrix at all", "min_variance_weights", [[1, 2], [2, 1]], expected=None),
        fn("Follow-up: the target is the middle return", "efficient_weights", I3, [1, 2, 3], 2, expected=[1 / 3, 1 / 3, 1 / 3], **F, **T),
        fn("Follow-up: a higher target tilts towards return", "efficient_weights", I3, [1, 2, 3], 2.5, expected=[1 / 12, 1 / 3, 7 / 12], **F, **T),
        fn("Follow-up: two assets leave no freedom", "efficient_weights", two, [0.05, 0.1], 0.08, expected=[0.4, 0.6], **F, **T),
        fn("Follow-up: a target above every asset needs a short", "efficient_weights", two, [0.05, 0.1], 0.12, expected=[-0.4, 1.4], **F, **T),
        fn("Follow-up: the minimum-variance return gives the minimum-variance weights", "efficient_weights",
           [[1, 0, 0], [0, 1, 0], [0, 0, 2]], [0.1, 0.2, 0.3], 0.18, expected=[0.4, 0.4, 0.2], **F, **T),
        fn("Follow-up: all expected returns equal", "efficient_weights", I3, [0.05, 0.05, 0.05], 0.05, expected=None, **F),
        fn("Follow-up: tangency, uncorrelated unit variances", "tangency_weights", I3, [1, 2, 3], expected=[1 / 6, 1 / 3, 1 / 2], **F, **T),
        fn("Follow-up: tangency for the two-asset example", "tangency_weights", two, [0.05, 0.1], expected=[39 / 76, 37 / 76], **F, **T),
        fn("Follow-up: the tangency return gives the tangency weights", "efficient_weights", I3, [1, 2, 3], 7 / 3, expected=[1 / 6, 1 / 3, 1 / 2], **F, **T),
        fn("Follow-up: tangency weights that cannot be scaled to sum to 1", "tangency_weights", [[1, 0], [0, 1]], [1, -1], expected=None, **F),
    ]
    for n in (4, 8):
        t.append(fn(f"Random covariance, n = {n}", "min_variance_weights", _cov(rng, n), hidden=True, **T))
    t.append(fn("Equal correlations 0.6, different volatilities", "min_variance_weights",
                [[round((0.1 * (i + 1)) * (0.1 * (j + 1)) * (1.0 if i == j else 0.6), 4) for j in range(5)] for i in range(5)], hidden=True, **T))
    t.append(fn("Five assets driven by two factors: singular", "min_variance_weights", _two_factor(rng, 5), expected=None, hidden=True))
    t.append(fn("Three impossible correlations: indefinite", "min_variance_weights", bad, expected=None, hidden=True))
    t.append(fn("Two impossible pairs: the determinant is positive, the matrix is still indefinite", "min_variance_weights",
                [[1, 2, 0, 0], [2, 1, 0, 0], [0, 0, 1, 2], [0, 0, 2, 1]], expected=None, hidden=True))
    for n in (4, 6):
        t.append(fn(f"Follow-up: random frontier portfolio, n = {n}", "efficient_weights", _cov(rng, n), _mu(rng, n), round(rng.uniform(0.03, 0.15), 3), hidden=True, **F, **T))
    t.append(fn("Follow-up: equal expected returns, n = 5", "efficient_weights", _cov(rng, 5), [0.07] * 5, 0.09, expected=None, hidden=True, **F))
    t.append(fn("Follow-up: frontier portfolio on an indefinite matrix", "efficient_weights", bad, [0.05, 0.06, 0.08], 0.07, expected=None, hidden=True, **F))
    for n in (4, 7):
        t.append(fn(f"Follow-up: random tangency portfolio, n = {n}", "tangency_weights", _cov(rng, n), _mu(rng, n), hidden=True, **F, **T))
    S = _cov(rng, 4)
    v = [1, -2, 1, 0]                                      # cov^-1 mu = v, whose entries sum to zero
    t.append(fn("Follow-up: random covariance, weights summing to zero", "tangency_weights", S,
                [round(sum(S[i][j] * v[j] for j in range(4)), 6) for i in range(4)], expected=None, hidden=True, **F))
    t.append(fn("Follow-up: tangency on an indefinite matrix", "tangency_weights", bad, [0.05, 0.06, 0.07], expected=None, hidden=True, **F))
    return t
