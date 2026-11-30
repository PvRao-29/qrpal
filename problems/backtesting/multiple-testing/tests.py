import math
import random
from fractions import Fraction
from engine.spec import fn

P = {"rtol": 1e-9}
T = {"rtol": 1e-7}
F = {"tag": "Follow-up"}
FT = {"tag": "Follow-up", "rtol": 1e-7}
SQRT_PI = math.sqrt(math.pi)


def tests():
    rng = random.Random(83)
    t = [
        fn("Twenty tests at the 5% level", "prob_any_false_positive", 20, 0.05,
           expected=float(1 - Fraction(19, 20) ** 20), **P),
        fn("One test", "prob_any_false_positive", 1, 0.05, expected=0.05, **P),
        # a Bonferroni-sized level: 1 - (1 - alpha)^n cancels in floating point; pinned from exact fractions
        fn("Five tests at a tiny level", "prob_any_false_positive", 5, 1e-10, expected=4.999999999e-10, hidden=True, **P),
        fn("Max of one normal", "expected_max_normal", 1, expected=0.0, rtol=1e-7, atol=1e-9),
        fn("Max of two normals", "expected_max_normal", 2, expected=1 / SQRT_PI, **T),
        fn("Max of three normals", "expected_max_normal", 3, expected=1.5 / SQRT_PI, **T),
        # a less famous closed form (it comes from a trivariate normal orthant probability)
        fn("Max of four normals", "expected_max_normal", 4, expected=3 / SQRT_PI * (0.5 + math.asin(1 / 3) / math.pi), **T),
        fn("Max of a hundred normals", "expected_max_normal", 100, **T),
    ]
    for i, (lo, hi) in enumerate([(6, 60), (100, 900), (1000, 6000)]):
        t.append(fn(f"Random n #{i + 1}", "expected_max_normal", rng.randint(lo, hi), hidden=True, **T))
    t.append(fn("Ten thousand normals", "expected_max_normal", 10000, hidden=True, **T))
    for i, (lo, hi) in enumerate([(5, 40), (40, 400)]):
        t.append(fn(f"Random family of tests #{i + 1}", "prob_any_false_positive", rng.randint(lo, hi),
                    round(rng.uniform(0.002, 0.08), 3), hidden=True, **P))

    t += [
        fn("Follow-up: best of two over four years", "lucky_sharpe", 2, 4.0, expected=0.5 / SQRT_PI, **FT),
        fn("Follow-up: best of a hundred over five years", "lucky_sharpe", 100, 5.0, **FT),
        # E[max] = 0, 0.5642, 0.8463, 1.0294 for 1, 2, 3, 4 trials
        fn("Follow-up: Sharpe 0.5 in one year", "trials_to_fake", 0.5, 1.0, expected=2, **F),
        fn("Follow-up: Sharpe 1 in one year", "trials_to_fake", 1.0, 1.0, expected=4, **F),
        fn("Follow-up: Sharpe 0 needs no luck", "trials_to_fake", 0.0, 5.0, expected=1, **F),
        fn("Follow-up: Sharpe 1 over four years", "trials_to_fake", 1.0, 4.0, **F),
    ]
    for i in range(2):
        t.append(fn(f"Follow-up: random trials and years #{i + 1}", "lucky_sharpe", rng.randint(10, 3000),
                    round(rng.uniform(0.5, 12.0), 2), hidden=True, **FT))
    for i, (zlo, zhi) in enumerate([(1.2, 2.2), (2.2, 3.0), (3.0, 3.7)]):
        years = round(rng.uniform(1.0, 8.0), 1)
        sharpe = round(rng.uniform(zlo, zhi) / math.sqrt(years), 2)
        t.append(fn(f"Follow-up: random Sharpe to fake #{i + 1}", "trials_to_fake", sharpe, years, hidden=True, **F))
    return t
