import random
from engine.spec import fn

T = {"rtol": 1e-9}
FIVE = [0.028, 0.5, 0.005, 0.045, 0.024]


def _bh(pvalues, q):
    """BH straight from its definition, by counting (independent of solution.py): the largest k such that at
    least k p-values are <= k q / m; reject every p-value at or below that line."""
    m = len(pvalues)
    for k in range(m, 0, -1):
        line = k * q / m
        if sum(1 for p in pvalues if p <= line) >= k:
            return [i for i, p in enumerate(pvalues) if p <= line]
    return []


def _screen(rng, m, n_real, strength):
    """p-values for m signals: n_real of them real (p-values pushed toward 0), the rest uniform noise."""
    ps = [round(rng.random() ** strength, 6) if i < n_real else round(rng.random(), 6) for i in range(m)]
    rng.shuffle(ps)
    return ps


def tests():
    rng = random.Random(5634)      # chosen so that two of the hidden screens separate BH from the step-down and one-line-each mistakes
    t = [
        fn("Bonferroni: five signals at 5%", "bonferroni", FIVE, 0.05, expected=[2]),
        fn("Bonferroni: nothing clears the bar", "bonferroni", [0.02, 0.03, 0.04], 0.05, expected=[]),
        fn("Bonferroni: one test is an ordinary test", "bonferroni", [0.03], 0.05, expected=[0]),
        fn("Bonferroni: no tests at all", "bonferroni", [], 0.05, expected=[]),
        fn("BH: five signals at 5%", "benjamini_hochberg", FIVE, 0.05, expected=[0, 2, 4]),
        fn("BH: the same five at 10%", "benjamini_hochberg", FIVE, 0.1, expected=[0, 2, 3, 4]),
        fn("BH: the smallest two fail their own lines, the third passes", "benjamini_hochberg",
           [0.5, 0.035, 0.02, 0.03], 0.05, expected=[1, 2, 3]),
        fn("BH: nothing passes", "benjamini_hochberg", [0.2, 0.9, 0.4, 0.6], 0.1, expected=[]),
        fn("BH: everything passes", "benjamini_hochberg", [0.04, 0.01, 0.03, 0.02], 0.05, expected=[0, 1, 2, 3]),
        fn("BH: tied p-values", "benjamini_hochberg", [0.03, 0.2, 0.03, 0.03, 0.7, 0.001], 0.07, expected=[0, 2, 3, 5]),
        fn("BH: no tests at all", "benjamini_hochberg", [], 0.1, expected=[]),
    ]
    for i, (m, n_real, strength, level) in enumerate(((37, 12, 3.0, 0.1), (153, 50, 3.0, 0.05), (987, 300, 2.5, 0.2))):
        ps = _screen(rng, m, n_real, strength)
        t.append(fn(f"BH: random screen of {m} signals", "benjamini_hochberg", ps, level, expected=_bh(ps, level), hidden=True))
        if i != 1:
            t.append(fn(f"Bonferroni: random screen of {m} signals", "bonferroni", ps, level, hidden=True))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: adjusted values for the five signals", "bh_adjusted", FIVE,
           expected=[0.14 / 3, 0.5, 0.025, 0.05625, 0.14 / 3], **F, **T),
        fn("Follow-up: one test is left alone", "bh_adjusted", [0.03], expected=[0.03], **F, **T),
        fn("Follow-up: equally spaced p-values all adjust to the largest", "bh_adjusted", [0.04, 0.01, 0.03, 0.02],
           expected=[0.04, 0.04, 0.04, 0.04], **F, **T),
        fn("Follow-up: ties and a zero", "bh_adjusted", [0.03, 0.2, 0.03, 0.0, 0.7, 0.03],
           expected=[0.045, 0.24, 0.045, 0.0, 0.7, 0.045], **F, **T),
    ]
    for m, n_real, strength in ((23, 5, 5.0), (410, 60, 4.0)):
        t.append(fn(f"Follow-up: random screen of {m} signals", "bh_adjusted", _screen(rng, m, n_real, strength),
                    hidden=True, **F, **T))
    return t


def scale(n):
    return fn(f"n={n}", "benjamini_hochberg", [((i * 7919 + 13) % 100003) / 100003 for i in range(n)], 0.1)


SCALE = {"sizes": [1000, 2000, 4000, 8000, 16000, 32000], "label": "m = number of p-values"}
