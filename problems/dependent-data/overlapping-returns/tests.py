import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def _returns(rng, n, sd=0.01, phi=0.0):
    out, prev = [], 0.0
    for _ in range(n):
        prev = phi * prev + rng.gauss(0.0003, sd)
        out.append(round(prev, 6))
    return out


def tests():
    rng = random.Random(8502)
    t = [
        # T = 3, h = 2: (r1 + r2) + (r2 + r3) = r1 + 2 r2 + r3, variance 6 sigma^2
        fn("Three days, two-day windows", "overlap_sum_variance", 3, 2, 1.0, expected=6.0, **T),
        fn("One-day windows are independent", "overlap_sum_variance", 10, 1, 2.0, expected=40.0, **T),
        fn("A single window", "overlap_sum_variance", 5, 5, 1.0, expected=5.0, **T),
        # T = 5, h = 3: counts 1, 2, 3, 2, 1
        fn("Five days, three-day windows", "overlap_sum_variance", 5, 3, 0.5, expected=19 * 0.25, **T),
        fn("Window longer than the sample", "overlap_sum_variance", 4, 6, 1.0, expected=None),
        fn("Factor, three days, two-day windows", "overlap_variance_factor", 3, 2, expected=1.5, **T),
        fn("Factor, five days, three-day windows", "overlap_variance_factor", 5, 3, expected=19 / 9, **T),
        fn("Factor for h = 1", "overlap_variance_factor", 250, 1, expected=1.0, **T),
        fn("Monthly returns from ten years of daily data", "overlap_variance_factor", 2520, 21, **T),
        fn("Factor when windows outnumber nothing", "overlap_variance_factor", 3, 4, expected=None),
        fn("Many short windows", "overlap_variance_factor", 10 ** 9, 20, hidden=True, **T),
        fn("Few long windows", "overlap_variance_factor", 1000, 990, hidden=True, **T),
        fn("Windows half the sample", "overlap_sum_variance", 2001, 1000, 0.02, hidden=True, **T),
        fn("Huge sample, long windows", "overlap_sum_variance", 10 ** 12, 250000, 0.01, hidden=True, **T),
    ]
    for i in range(4):
        TT = rng.randint(5, 3000)
        h = rng.randint(1, TT)
        t.append(fn(f"Random T and h #{i + 1}", "overlap_variance_factor", TT, h, hidden=True, **T))

    t += [
        # R = [3, 5, 7]: deviations -2, 0, 2, g0 = 8/3, g1 = 0
        fn("Follow-up: a trend, two-day windows", "hansen_hodrick_se", [1, 2, 3, 4], 2, expected=math.sqrt(8 / 9), **F),
        fn("Follow-up: h = 1 is the i.i.d. standard error", "hansen_hodrick_se", [1, 2, 3, 4], 1,
           expected=math.sqrt(1.25 / 4), **F),
        # R = [1, -1, 1, -1]: g0 = 1, g1 = -3/4, S = -1/2
        fn("Follow-up: flat weights can go negative", "hansen_hodrick_se", [1, 0, -1, 2, -3], 2, expected=None, tag="Follow-up"),
        fn("Follow-up: one window", "hansen_hodrick_se", [0.01, 0.02, -0.01], 3, expected=None, tag="Follow-up"),
        fn("Follow-up: window too long", "hansen_hodrick_se", [0.01, 0.02], 3, expected=None, tag="Follow-up"),
        fn("Follow-up: a short return series, 3-day windows", "hansen_hodrick_se",
           [0.012, -0.004, 0.007, 0.001, -0.015, 0.009, 0.003, -0.002, 0.011, -0.006], 3, **F),
        fn("Follow-up: a year of daily returns, weekly windows", "hansen_hodrick_se", _returns(rng, 252), 5, hidden=True, **F),
        fn("Follow-up: autocorrelated returns, monthly windows", "hansen_hodrick_se", _returns(rng, 300, phi=0.2), 21,
           hidden=True, **F),
        fn("Follow-up: windows longer than half the sample", "hansen_hodrick_se", _returns(rng, 60), 40, hidden=True, **F),
        fn("Follow-up: ten years, monthly windows", "hansen_hodrick_se", _returns(rng, 2520), 21, hidden=True, **F),
    ]
    return t
