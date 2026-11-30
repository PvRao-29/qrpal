import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(3508)
    # n = 2, mean 1/2: p_k proportional to r^k with (r + 2 r^2) / (1 + r + r^2) = 1/2, i.e. 3 r^2 + r - 1 = 0
    r = (math.sqrt(13) - 1) / 6
    z = 1 + r + r * r
    t = [
        fn("One coin: the mean fixes everything", "maxent_mean", 1, 0.3, expected=[0.7, 0.3], **T),
        fn("Mean in the middle", "maxent_mean", 2, 1.0, expected=[1 / 3, 1 / 3, 1 / 3], **T),
        fn("Mean in the middle, n = 4", "maxent_mean", 4, 2.0, expected=[0.2] * 5, **T),
        fn("Three points, mean 1/2", "maxent_mean", 2, 0.5, expected=[1 / z, r / z, r * r / z], **T),
        fn("A single point", "maxent_mean", 0, 0.0, expected=[1.0], **T),
        fn("Mean at the bottom", "maxent_mean", 3, 0.0, expected=[1.0, 0.0, 0.0, 0.0], **T),
        fn("Mean at the top", "maxent_mean", 3, 3.0, expected=[0.0, 0.0, 0.0, 1.0], **T),
        fn("Ten levels, mean 2.5", "maxent_mean", 10, 2.5, **T),
        fn("Four levels, mean 2.9", "maxent_mean", 3, 2.9, **T),
    ]
    t += [
        fn("A thousand levels, mean 0.001", "maxent_mean", 1000, 0.001, hidden=True, **T),
        fn("A thousand levels, mean 999.5", "maxent_mean", 1000, 999.5, hidden=True, **T),
        fn("Mean a millionth above the bottom", "maxent_mean", 50, 1e-6, hidden=True, **T),
        fn("Mean a millionth below the top", "maxent_mean", 7, 6.999999, hidden=True, **T),
        fn("Random n and mean", "maxent_mean", 200, round(rng.uniform(0, 200), 4), hidden=True, **T),
        fn("Four levels, random mean", "maxent_mean", 3, round(rng.uniform(0, 3), 6), hidden=True, **T),
        fn("Three levels, random mean", "maxent_mean", 2, round(rng.uniform(0, 2), 6), hidden=True, **T),
    ]
    rets = [round(rng.gauss(0.0, 0.02), 5) for _ in range(250)]
    mu = sum(rets) / len(rets)
    sd = math.sqrt(sum((x - mu) ** 2 for x in rets) / len(rets))
    prior = [rng.uniform(0.5, 1.5) for _ in range(250)]
    prior = [p / sum(prior) for p in prior]
    t += [
        fn("Follow-up: the prior already has the mean", "tilt_to_mean", [-1.0, 0.0, 1.0], [1 / 3, 1 / 3, 1 / 3], 0.0,
           expected=[1 / 3, 1 / 3, 1 / 3], **F, **T),
        fn("Follow-up: two scenarios, no freedom", "tilt_to_mean", [-1.0, 1.0], [0.5, 0.5], 0.2, expected=[0.4, 0.6],
           **F, **T),
        fn("Follow-up: three scenarios, a view on the mean", "tilt_to_mean", [-1.0, 0.0, 2.0], [0.2, 0.5, 0.3], 0.5,
           **F, **T),
        fn("Follow-up: a target outside the scenarios", "tilt_to_mean", [-1.0, 1.0], [0.5, 0.5], 2.0, expected=None,
           **F),
        # m is the largest value: the prior's weight on the scenarios that attain it, renormalised (0.2 : 0.3)
        fn("Follow-up: the target is the best scenario", "tilt_to_mean", [1.0, 3.0, 3.0, 2.0], [0.1, 0.2, 0.3, 0.4],
           3.0, expected=[0.0, 0.4, 0.6, 0.0], **F, **T),
        fn("Follow-up: a uniform prior gives maximum entropy", "tilt_to_mean", [0.0, 1.0, 2.0, 3.0, 4.0, 5.0],
           [1 / 6] * 6, 1.25, **F, **T),
        fn("Follow-up: 250 returns, mean raised by half a standard deviation", "tilt_to_mean", rets,
           [1 / 250] * 250, round(mu + 0.5 * sd, 6), hidden=True, **F, **T),
        fn("Follow-up: 250 returns, uneven prior, mean lowered", "tilt_to_mean", rets, prior, round(mu - sd, 6),
           hidden=True, **F, **T),
        fn("Follow-up: three scenarios, random view", "tilt_to_mean", [-0.05, 0.01, 0.03], [0.25, 0.5, 0.25],
           round(rng.uniform(-0.05, 0.03), 6), hidden=True, **F, **T),
    ]
    return t
