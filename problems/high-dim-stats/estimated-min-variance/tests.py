import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}

# Independent pins for two assets. With N = 2 the ratio is 1 + (z21 / Z22)^2 * Z22 = 1 + t^2 / n, where
# t = z21 / sqrt(Z22) is Student t with n degrees of freedom (E[t^2] = n / (n - 2)): so 1 + 1/(n - 2).
# n = T - 1 with the mean estimated, n = T with the mean known.


def _cov(rng, n):
    vol = [round(rng.uniform(0.1, 0.4), 2) for _ in range(n)]
    load = [rng.uniform(0.3, 0.8) for _ in range(n)]
    return [[round(vol[i] * vol[j] * (1.0 if i == j else load[i] * load[j]), 4) for j in range(n)] for i in range(n)]


def tests():
    rng = random.Random(1952)
    F = {"tag": "Follow-up"}
    t = [
        fn("One asset: nothing to estimate in the weights", "oos_variance_ratio", 1, 5, expected=1.0, **T),
        fn("Two assets, ten days", "oos_variance_ratio", 2, 10, expected=1 + 1 / 7, **T),
        fn("Two assets, a year of days", "oos_variance_ratio", 2, 252, expected=1 + 1 / 249, **T),
        fn("Ten assets, twelve days", "oos_variance_ratio", 10, 12, **T),
        fn("Ten assets, eleven days: infinite expected variance", "oos_variance_ratio", 10, 11, expected=None),
        fn("Ten assets, ten days: S is singular", "oos_variance_ratio", 10, 10, expected=None),
        fn("100 stocks, one year", "oos_variance_ratio", 100, 252, **T),
        fn("In sample, one asset: the unbiased variance", "in_sample_ratio", 1, 20, expected=1.0, **T),
        fn("In sample, two assets, ten days", "in_sample_ratio", 2, 10, **T),
        fn("In sample, 100 stocks, one year", "in_sample_ratio", 100, 252, **T),
        fn("In sample, ten assets, ten days: singular", "in_sample_ratio", 10, 10, expected=None),
    ]
    t += [
        fn("A million days", "oos_variance_ratio", 50, 10 ** 6, hidden=True, **T),
        fn("Just enough days, N = 30", "oos_variance_ratio", 30, 32, hidden=True, **T),
        fn("One asset, two days", "oos_variance_ratio", 1, 2, expected=1.0, hidden=True, **T),
        fn("In sample: just invertible, N = 30", "in_sample_ratio", 30, 31, hidden=True, **T),
        fn("In sample: one day", "in_sample_ratio", 1, 1, expected=None, hidden=True),
        fn("In sample: 7 assets, 60 days", "in_sample_ratio", 7, 60, hidden=True, **T),
        fn("120 assets, two years", "oos_variance_ratio", 120, 504, hidden=True, **T),
    ]
    t += [
        fn("Follow-up: known mean, two assets, ten days", "oos_variance_ratio_known_mean", 2, 10, expected=1 + 1 / 8, **F, **T),
        fn("Follow-up: known mean, ten assets, eleven days", "oos_variance_ratio_known_mean", 10, 11, **F, **T),
        fn("Follow-up: known mean, ten assets, ten days", "oos_variance_ratio_known_mean", 10, 10, expected=None, **F),
        # sigma2_min = 1 / (1 + 1/4) = 0.8, times 8/7
        fn("Follow-up: expected variance, two uncorrelated assets", "expected_oos_variance", [[1, 0], [0, 4]], 10,
           expected=0.8 * 8 / 7, **F, **T),
        fn("Follow-up: expected variance, two correlated assets", "expected_oos_variance", [[0.04, 0.006], [0.006, 0.09]], 60, **F, **T),
        fn("Follow-up: too few days", "expected_oos_variance", [[1, 0], [0, 4]], 3, expected=None, **F),
        fn("Follow-up: not positive definite", "expected_oos_variance", [[1, 1], [1, 1]], 50, expected=None, **F),
        fn("Follow-up: random covariance, 6 assets, 40 days", "expected_oos_variance", _cov(rng, 6), 40, hidden=True, **F, **T),
        fn("Follow-up: random covariance, 8 assets, 10 days", "expected_oos_variance", _cov(rng, 8), 10, hidden=True, **F, **T),
        fn("Follow-up: known mean, 40 assets, 42 days", "oos_variance_ratio_known_mean", 40, 42, hidden=True, **F, **T),
    ]
    return t
