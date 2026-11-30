import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-15}


def _dist(rng, m, tiny=False):
    w = [rng.random() ** 3 for _ in range(m)]
    if tiny:
        w = [x * 10 ** rng.uniform(-300, 0) for x in w]
    s = sum(w)
    return [x / s for x in w]


def tests():
    rng = random.Random(4508)
    t = [
        # ratios 4, 1, 1/4: take the first outcome (size 0.1, power 0.4) and 0.05/0.4 of the second
        fn("Three outcomes", "np_power", [0.1, 0.4, 0.5], [0.4, 0.4, 0.2], 0.15, expected=0.45, **T),
        fn("Size zero, nothing free", "np_power", [0.5, 0.5], [0.9, 0.1], 0.0, expected=0.0, **T),
        fn("An outcome impossible under the null", "np_power", [0.0, 0.5, 0.5], [0.3, 0.6, 0.1], 0.0, expected=0.3, **T),
        fn("Identical hypotheses: power equals size", "np_power", [0.2, 0.3, 0.5], [0.2, 0.3, 0.5], 0.05, expected=0.05, **T),
        fn("Enough size for everything", "np_power", [0.2, 0.3, 0.5], [0.0, 0.6, 0.4], 0.9, expected=1.0, **T),
        fn("A fair die against a loaded one", "np_power", [1 / 6] * 6, [0.1, 0.1, 0.1, 0.1, 0.1, 0.5], 0.05,
           expected=0.15, **T),
        fn("Ratios from tiny null probabilities", "np_power", [1e-300, 1e-200, 1 - 1e-200 - 1e-300], [0.25, 0.25, 0.5],
           1e-250, **T),
    ]
    for i in range(5):
        m = rng.choice([4, 10, 40])
        t.append(fn(f"Random pair of distributions, hidden #{i + 1}", "np_power", _dist(rng, m, tiny=(i == 4)),
                    _dist(rng, m), round(rng.uniform(0.001, 0.3), 4), hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        # n = 10, p0 = 1/2: P(X >= 9) = 11/1024; alpha = 0.05 sits between P(X >= 8) = 56/1024 and that
        fn("Follow-up: ten fair flips at 5%", "binomial_mp_test", 10, 0.5, 0.75, 0.05,
           expected=[8, (0.05 - 11 / 1024) / (45 / 1024), 0.75 ** 10 + 10 * 0.75 ** 9 * 0.25
                     + (0.05 - 11 / 1024) / (45 / 1024) * 45 * 0.75 ** 8 * 0.25 ** 2], **F, **T),
        fn("Follow-up: one flip", "binomial_mp_test", 1, 0.5, 0.9, 0.1, expected=[1, 0.2, 0.18], **F, **T),
        fn("Follow-up: a hundred trials at 1%", "binomial_mp_test", 100, 0.3, 0.4, 0.01, **F, **T),
        fn("Follow-up: two thousand trials, size 1e-50", "binomial_mp_test", 2000, 0.5, 0.6, 1e-50, **F, **T),
        fn("Follow-up: a rare event", "binomial_mp_test", 500, 0.001, 0.01, 0.05, **F, **T),
    ]
    for i in range(4):
        n = rng.choice([15, 80, 400, 1500])
        p0 = round(rng.uniform(0.05, 0.8), 3)
        p1 = round(min(0.99, p0 + rng.uniform(0.01, 0.15)), 3)
        t.append(fn(f"Follow-up: hidden #{i + 1}", "binomial_mp_test", n, p0, p1, 10 ** -rng.uniform(1, 8),
                    hidden=True, **F, **T))
    return t
