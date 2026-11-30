import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(8501)
    t = [
        # hand computations: n = 2 has one pair at lag 1, n = 3 has two at lag 1 and one at lag 2
        fn("White noise: sigma^2 / n", "mean_variance_ar1", 0.0, 2.0, 10, expected=0.4, **T),
        fn("Two observations, phi = 0.5", "mean_variance_ar1", 0.5, 1.0, 2, expected=1.0, **T),
        fn("Three observations, phi = 0.5", "mean_variance_ar1", 0.5, 1.0, 3, expected=22 / 27, **T),
        fn("Two observations, phi = -0.5", "mean_variance_ar1", -0.5, 1.0, 2, expected=1 / 3, **T),
        fn("One observation is the stationary variance", "mean_variance_ar1", 0.9, 1.0, 1, expected=1 / (0.1 * 1.9), **T),
        fn("n_eff of white noise", "effective_sample_size", 0.0, 50, expected=50.0, **T),
        fn("n_eff, two observations, phi = 0.5", "effective_sample_size", 0.5, 2, expected=4 / 3, **T),
        fn("n_eff, three observations, phi = 0.5", "effective_sample_size", 0.5, 3, expected=18 / 11, **T),
        fn("Negative phi: more than n", "effective_sample_size", -0.5, 2, expected=4.0, **T),
        fn("A year of daily data, phi = 0.3", "effective_sample_size", 0.3, 252, **T),
        fn("Near a unit root, n = 4", "effective_sample_size", 1 - 1e-8, 4, hidden=True, **T),
        fn("Near a unit root, variance of the mean", "mean_variance_ar1", 1 - 1e-8, 0.01, 5, hidden=True, **T),
        fn("Near phi = -1, even n", "effective_sample_size", -0.999999, 6, hidden=True, **T),
        fn("Near phi = -1, odd n", "mean_variance_ar1", -0.999999, 1.0, 7, hidden=True, **T),
        fn("A trillion observations", "mean_variance_ar1", 0.3, 0.5, 10 ** 12, hidden=True, **T),
        fn("A billion observations, n_eff", "effective_sample_size", 0.95, 10 ** 9, hidden=True, **T),
        fn("Persistent, n(1 - phi) about 1", "effective_sample_size", 0.9999, 12000, hidden=True, **T),
    ]
    for i in range(4):
        phi = round(rng.uniform(-0.95, 0.99), 4)
        t.append(fn(f"Random phi and n #{i + 1}", "effective_sample_size", phi, rng.randint(2, 5000), hidden=True, **T))
        t.append(fn(f"Random variance of the mean #{i + 1}", "mean_variance_ar1", phi, round(rng.uniform(0.1, 3), 3),
                    rng.randint(1, 400), hidden=True, **T))

    t += [
        fn("Follow-up: limit for white noise", "ess_ratio_limit", 0.0, expected=1.0, **F),
        fn("Follow-up: limit at phi = 0.5", "ess_ratio_limit", 0.5, expected=1 / 3, **F),
        fn("Follow-up: limit at phi = -0.5", "ess_ratio_limit", -0.5, expected=3.0, **F),
        fn("Follow-up: limit at phi = 0.99", "ess_ratio_limit", 0.99, **F),
        fn("Follow-up: limit, hidden", "ess_ratio_limit", 0.37, hidden=True, **F),
        fn("Follow-up: naive SE is right for white noise", "naive_se_ratio", 0.0, 30, expected=1.0, **F),
        fn("Follow-up: naive SE, two observations", "naive_se_ratio", 0.5, 2, expected=math.sqrt(3), **F),
        fn("Follow-up: naive SE, negative phi", "naive_se_ratio", -0.5, 2, expected=math.sqrt(1 / 3), **F),
        fn("Follow-up: one observation has no s^2", "naive_se_ratio", 0.5, 1, expected=None, tag="Follow-up"),
        fn("Follow-up: naive SE, a year at phi = 0.2", "naive_se_ratio", 0.2, 252, **F),
        fn("Follow-up: naive SE near a unit root", "naive_se_ratio", 1 - 1e-8, 4, hidden=True, **F),
        fn("Follow-up: naive SE, huge n", "naive_se_ratio", 0.9, 10 ** 10, hidden=True, **F),
        fn("Follow-up: naive SE, persistent and short", "naive_se_ratio", 0.999, 50, hidden=True, **F),
        fn("Follow-up: naive SE, random", "naive_se_ratio", round(rng.uniform(-0.9, 0.95), 4), rng.randint(2, 3000),
           hidden=True, **F),
    ]
    return t
