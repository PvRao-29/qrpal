import random
from engine.spec import fn

T = {"rtol": 1e-12, "atol": 0.0}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(501)
    t = [
        # pinned values: the Taylor series ln(1+x) = x - x^2/2 + x^3/3, e^x - 1 = x + x^2/2 + x^3/6 to full precision
        fn("log1p of a tiny return", "log1p", 1e-10, expected=1e-10 - 5e-21 + 1e-30 / 3, **T),
        fn("log1p below the rounding of 1 + x", "log1p", 1e-17, expected=1e-17, **T),
        fn("log1p of an ordinary number", "log1p", -0.5, expected=-0.6931471805599453, **T),
        fn("log1p of zero", "log1p", 0.0, expected=0.0, **T),
        fn("expm1 of a tiny number", "expm1", 1e-10, expected=1e-10 + 5e-21 + 1e-30 / 6, **T),
        fn("expm1 of zero", "expm1", 0.0, expected=0.0, **T),
        fn("expm1 far below zero", "expm1", -50.0, **T),
        fn("expm1 of one", "expm1", 1.0, expected=1.718281828459045, **T),
    ]
    for i in range(3):
        x = rng.choice([1, -1]) * 10 ** rng.uniform(-15, -5)
        t.append(fn(f"Hidden small log1p #{i + 1}", "log1p", x, hidden=True, **T))
    t += [
        fn("Hidden log1p near -1", "log1p", -0.999999999999, hidden=True, **T),
        fn("Hidden log1p of a huge number", "log1p", 1e300, hidden=True, **T),
        fn("Hidden log1p of a subnormal-sized number", "log1p", 1e-300, hidden=True, **T),
        fn("Hidden log1p of a moderate number", "log1p", round(rng.uniform(0.01, 5), 6), hidden=True, **T),
    ]
    for i in range(3):
        x = rng.choice([1, -1]) * 10 ** rng.uniform(-15, -5)
        t.append(fn(f"Hidden small expm1 #{i + 1}", "expm1", x, hidden=True, **T))
    t += [
        fn("Hidden expm1 of a large number", "expm1", 700.0, hidden=True, **T),
        fn("Hidden expm1 just above the cut-off", "expm1", 3e-16, hidden=True, **T),
        fn("Hidden expm1 of -1", "expm1", -1.0, hidden=True, **T),
        fn("Hidden expm1 of a moderate number", "expm1", round(rng.uniform(-3, 3), 6), hidden=True, **T),
    ]

    t += [
        fn("Follow-up: two years at 5%", "compound", 0.05, 2, expected=0.1025, **T, **F),
        fn("Follow-up: no time", "compound", 0.05, 0, expected=0.0, **T, **F),
        fn("Follow-up: a picobasis rate for a year", "compound", 1e-12, 252, expected=2.52e-10 + 252 * 251 / 2 * 1e-24, **T, **F),
        fn("Follow-up: half a period of a loss", "compound", -0.01, 0.5, **T, **F),
        fn("Follow-up: hidden tiny rate, many periods", "compound", 3e-9, 5000, hidden=True, **T, **F),
        fn("Follow-up: hidden tiny rate, fractional periods", "compound", -7e-14, 0.25, hidden=True, **T, **F),
        fn("Follow-up: hidden large rate", "compound", 9.0, 300, hidden=True, **T, **F),
        fn("Follow-up: hidden random", "compound", round(rng.uniform(-0.5, 0.5), 5), round(rng.uniform(0, 50), 2), hidden=True, **T, **F),
    ]
    return t
