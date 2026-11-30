import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
EX = [1, 2, 3, 4, 10]


def tests():
    rng = random.Random(4605)
    t = [
        fn("Three observations", "distinct_resamples", 3, expected=10),
        fn("One observation", "distinct_resamples", 1, expected=1),
        fn("Ten observations", "distinct_resamples", 10, expected=92378),          # C(19, 10)
        fn("Thirty observations", "distinct_resamples", 30, expected=math.comb(59, 30)),
        fn("Two points, plug-in sd", "exact_bootstrap", [0, 1], "plugin_sd", expected=[-0.25, 0.25], **T),
        # Var*(mean*) = plug-in variance / n = 10 / 5
        fn("Mean of five", "exact_bootstrap", EX, "mean", expected=[0.0, math.sqrt(2.0)], **T),
        fn("Median of five", "exact_bootstrap", EX, "median", **T),
        fn("Midrange of five", "exact_bootstrap", EX, "midrange", **T),
        fn("Plug-in sd of five", "exact_bootstrap", EX, "plugin_sd", **T),
        # pmf of the median over 27 resamples: 7, 13, 7 (by hand)
        fn("Median of 1, 2, 3", "exact_bootstrap", [1, 2, 3], "median", expected=[0.0, math.sqrt(14 / 27)], **T),
        fn("A single observation", "exact_bootstrap", [4.5], "plugin_sd", expected=[0.0, 0.0], **T),
        fn("Repeated values, median of six", "exact_bootstrap", [2, 2, 5, 2, 7, 7], "median", **T),
    ]
    for i, (n, stat) in enumerate([(9, "median"), (9, "plugin_sd"), (8, "midrange"), (9, "mean"), (7, "plugin_sd"),
                                   (8, "median")]):
        xs = [round(rng.gauss(0, 1), 3) for _ in range(n)]
        t.append(fn(f"{stat}, {n} points, hidden #{i + 1}", "exact_bootstrap", xs, stat, hidden=True, **T))
    t.append(fn("Skewed sample, plug-in sd of nine", "exact_bootstrap",
                [round(rng.expovariate(1.0), 3) for _ in range(9)], "plugin_sd", hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: 1, 2, 3", "bootstrap_median", [1, 2, 3], expected=[0.0, math.sqrt(14 / 27)], **F, **T),
        fn("Follow-up: the five points again", "bootstrap_median", EX, **F, **T),
        fn("Follow-up: even n", "bootstrap_median", [1, 2, 3, 4], expected=None, **F, **T),
        fn("Follow-up: one point", "bootstrap_median", [7.0], expected=[0.0, 0.0], **F, **T),
        fn("Follow-up: all equal", "bootstrap_median", [3.0] * 11, expected=[0.0, 0.0], **F, **T),
    ]
    t.append(fn("Follow-up: 201 normal points", "bootstrap_median", [round(rng.gauss(0, 1), 4) for _ in range(201)],
                hidden=True, **F, **T))
    t.append(fn("Follow-up: 1001 points at a level of 10^4", "bootstrap_median",
                [round(1e4 + rng.gauss(0, 1), 4) for _ in range(1001)], hidden=True, **F, **T))
    t.append(fn("Follow-up: 75 points with many ties", "bootstrap_median", [rng.randint(0, 6) for _ in range(75)],
                hidden=True, **F, **T))
    return t
