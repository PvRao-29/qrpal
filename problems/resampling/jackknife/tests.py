import math
import random
from engine.spec import fn

T = {"rtol": 1e-8, "atol": 1e-9}
EX = [1, 2, 3, 4, 10]


def _sample(rng, n, mu, sd, digits=4):
    return [round(rng.gauss(mu, sd), digits) for _ in range(n)]


def tests():
    rng = random.Random(4603)
    t = [
        fn("Mean: worked example", "jackknife", EX, "mean", expected=[4.0, 0.0, math.sqrt(2.5)], **T),
        # leave-one-out values 9.6875, 11.25, 12.1875, 12.5, 1.25 (by hand); corrected value 12.5 = s^2
        fn("Plug-in variance: worked example", "jackknife", EX, "plugin_variance",
           expected=[10.0, -2.5, math.sqrt(0.8 * 87.3046875)], **T),
        # x_bar^2 = 16; corrected = x_bar^2 - s^2 / n = 16 - 2.5, so the bias estimate is +2.5
        fn("Mean squared: worked example", "jackknife", EX, "mean_squared", **T),
        fn("Two observations", "jackknife", [0.0, 2.0], "plugin_variance", expected=[1.0, -1.0, 0.0], **T),
        fn("One observation", "jackknife", [3.0], "mean", expected=None, **T),
        fn("Constant data", "jackknife", [2.5] * 6, "plugin_variance", expected=[0.0, 0.0, 0.0], **T),
        fn("Mean squared of a centred sample", "jackknife", [-3, -1, 0, 1, 3], "mean_squared", **T),
    ]
    t.append(fn("Mean, 2000 points", "jackknife", _sample(rng, 2000, 0.3, 2.0), "mean", hidden=True, **T))
    t.append(fn("Plug-in variance, 500 skewed points", "jackknife",
                [round(rng.expovariate(1.0), 4) for _ in range(500)], "plugin_variance", hidden=True, **T))
    # every value within a few units of a million: E[x^2] - E[x]^2 keeps no digits of a variance near 1
    t.append(fn("Plug-in variance at a level of a million", "jackknife",
                [round(1e6 + rng.gauss(0, 1), 4) for _ in range(300)], "plugin_variance", hidden=True, **T))
    t.append(fn("Mean squared, 1000 points", "jackknife", _sample(rng, 1000, 0.5, 1.0), "mean_squared", hidden=True, **T))
    t.append(fn("Mean squared, ten points", "jackknife", _sample(rng, 10, -1.0, 2.0), "mean_squared", hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: median, worked example", "jackknife", EX, "median", expected=[3.0, 0.0, math.sqrt(0.8)], **F, **T),
        # even n: leave-one-out medians are 3 or 4 only, se = gap sqrt(n - 1) / 2 = sqrt(5) / 2
        fn("Follow-up: median, even n", "jackknife", [1, 2, 3, 4, 10, 11], "median",
           expected=[3.5, 0.0, math.sqrt(5) / 2], **F, **T),
        fn("Follow-up: median with ties", "jackknife", [2, 2, 2, 5, 7, 7, 1], "median", **F, **T),
        fn("Follow-up: median, 1999 points", "jackknife", _sample(rng, 1999, 0.0, 1.0), "median", hidden=True, **F, **T),
        fn("Follow-up: median, 64 points", "jackknife", _sample(rng, 64, 2.0, 1.0, 2), "median", hidden=True, **F, **T),
    ]
    return t
