import math
import random
from engine.spec import fn

T = {"rtol": 1e-8}


def _sample(rng, n, k, lam, cens_lo, cens_hi):
    times, obs = [], []
    for _ in range(n):
        t = lam * (-math.log(rng.random())) ** (1 / k)
        c = lam * rng.uniform(cens_lo, cens_hi)
        times.append(float(f"{min(t, c):.6g}"))
        obs.append(1 if t <= c else 0)
    return times, obs


def tests():
    rng = random.Random(4514)
    t = [
        fn("Three failures", "exponential_censored", [1, 2, 3], [1, 1, 1], expected=[0.5, 0.5 / math.sqrt(3)], **T),
        # two failures in 10 units of total time on test
        fn("One unit still running", "exponential_censored", [2, 3, 5], [1, 0, 1], expected=[0.2, 0.2 / math.sqrt(2)], **T),
        fn("Nothing failed", "exponential_censored", [4, 7], [0, 0], expected=None),
        fn("Mostly censored", "exponential_censored", [0.5, 9, 9, 9, 9], [1, 0, 0, 0, 0], expected=[1 / 36.5, 1 / 36.5], **T),
    ]
    times, obs = _sample(rng, 80, 1.0, 2.0, 0.5, 4.0)
    t.append(fn("Exponential sample, hidden", "exponential_censored", times, obs, hidden=True, **T))

    P2 = {"tag": "Part 2"}
    t += [
        fn("Part 2: log-likelihood, exponential case", "weibull_loglik", [1, 2], [1, 1], 1.0, 1.0, expected=-3.0, **P2, **T),
        fn("Part 2: log-likelihood with a censored unit", "weibull_loglik", [1, 2], [1, 0], 1.0, 1.0, expected=-3.0, **P2, **T),
        fn("Part 2: log-likelihood, shape 2", "weibull_loglik", [1], [1], 2.0, 1.0, expected=math.log(2) - 1, **P2, **T),
        fn("Part 2: log-likelihood, a general point", "weibull_loglik", [0.3, 1.7, 2.2, 4.0], [1, 1, 0, 1], 1.4, 2.5, **P2, **T),
        fn("Part 2: three failures", "weibull_censored", [1, 2, 3], [1, 1, 1], **P2, **T),
        fn("Part 2: with censoring", "weibull_censored", [2, 3, 5], [1, 0, 1], **P2, **T),
        # shape solves k tanh(k / 2) = 2
        fn("Part 2: two failures, at 1 and e", "weibull_censored", [1, math.e], [1, 1], **P2, **T),
        fn("Part 2: nothing failed", "weibull_censored", [4, 7], [0, 0], expected=None, **P2),
        fn("Part 2: identical failure times", "weibull_censored", [3, 3, 3], [1, 1, 1], expected=None, **P2),
        fn("Part 2: failures at the longest time", "weibull_censored", [3, 3, 2], [1, 1, 0], expected=None, **P2),
        fn("Part 2: a unit outlasts the failures", "weibull_censored", [2, 2, 3], [1, 1, 0], **P2, **T),
        # (t / lam)^k with t = 1e30 and k = 35: t**k overflows, logs do not
        fn("Part 2: huge times, tightly clustered", "weibull_censored", [1e30 * (1 + 0.01 * i) for i in range(-5, 6)],
           [1] * 11, **P2, **T),
    ]
    for i, (n, k, lam, a, b) in enumerate(((40, 1.7, 3.0, 0.3, 3.0), (200, 0.6, 1e-4, 0.5, 5.0),
                                           (25, 4.0, 80.0, 0.8, 1.5), (120, 12.0, 1e12, 0.9, 1.2))):
        times, obs = _sample(rng, n, k, lam, a, b)
        t.append(fn(f"Part 2: Weibull sample, hidden #{i + 1}", "weibull_censored", times, obs, hidden=True, **P2, **T))
    times, obs = _sample(rng, 30, 2.5, 5.0, 0.5, 2.0)
    t.append(fn("Part 2: log-likelihood, hidden", "weibull_loglik", times, obs, 2.2, 4.6, hidden=True, **P2, **T))
    return t
