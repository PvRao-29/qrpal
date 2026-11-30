import math
import random
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-6, "atol": 1e-9}


def ar1_path(rng, n, c, phi, sd, start, digits=3):
    """A seeded AR(1) sample path, rounded so the displayed inputs are readable."""
    x, out = start, []
    for _ in range(n):
        out.append(round(x, digits))
        x = c + phi * x + rng.gauss(0, sd)
    return out


SPREAD = [0.42, 0.61, 0.18, -0.25, 0.07, -0.33, -0.52, 0.11, 0.36, 0.05, -0.19, 0.28]


def tests():
    rng = random.Random(42)
    reverting = ar1_path(rng, 60, 0.5, 0.6, 1.0, 1.0)
    persistent = ar1_path(rng, 200, 2.0, 0.98, 1.0, 100.0, digits=2)      # price-like level, near unit root
    walk = ar1_path(rng, 150, 0.0, 1.0, 1.0, 20.0)
    short = ar1_path(rng, 9, 0.2, 0.3, 1.0, 0.0)
    return [
        fn("Worked example", "fit_ar1", [1, 2, 2, 3], expected=[1.5, 0.5], **T),
        fn("Doubling series", "fit_ar1", [1, 2, 4, 8, 16], expected=[0.0, 2.0], **T),
        fn("Straight line looks like a unit root", "fit_ar1", [1, 2, 3, 4, 5], expected=[1.0, 1.0], **T),
        fn("Three points: the line through two pairs", "fit_ar1", [2, 5, 3], expected=[19 / 3, -2 / 3], **T),
        fn("Hand-computed five points", "fit_ar1", [0, 1, 0, 1, 1], expected=[1.0, -0.5], **T),
        fn("A small spread series", "fit_ar1", SPREAD, **T),
        fn("Two points are not enough", "fit_ar1", [1, 2], expected=None),
        fn("Regressor never moves", "fit_ar1", [4, 4, 4, 9], expected=None),
        fn("Mean-reverting path", "fit_ar1", reverting, hidden=True, **T),
        fn("Near unit root at a price-like level", "fit_ar1", persistent, hidden=True, **T),
        fn("Random walk path", "fit_ar1", walk, hidden=True, **T),

        fn("Follow-up: residual sd, worked example", "residual_sd", [1, 2, 2, 3], expected=math.sqrt(0.5), **FU),
        fn("Follow-up: residual sd, five points", "residual_sd", [0, 1, 0, 1, 1], expected=0.5, **FU),
        fn("Follow-up: perfect fit has no residual", "residual_sd", [1, 2, 4, 8, 16], expected=0.0, **FU),
        fn("Follow-up: three points leave no degrees of freedom", "residual_sd", [2, 5, 3], expected=None, tag="Follow-up"),
        fn("Follow-up: t-statistic, worked example", "mean_reversion_t", [1, 2, 2, 3], expected=-1 / math.sqrt(3), **FU),
        fn("Follow-up: t-statistic, five points", "mean_reversion_t", [0, 1, 0, 1, 1], expected=-3.0, **FU),
        fn("Follow-up: t-statistic of the spread series", "mean_reversion_t", SPREAD, **FU),
        fn("Follow-up: constant series", "mean_reversion_t", [7, 7, 7, 7, 7], expected=None, tag="Follow-up"),
        fn("Follow-up: a perfect fit has no standard error", "mean_reversion_t", [1, 2, 4, 8, 16], expected=None,
           tag="Follow-up", hidden=True),
        fn("Follow-up: residual sd of a mean-reverting path", "residual_sd", reverting, hidden=True, **FU),
        fn("Follow-up: t-statistic of a mean-reverting path", "mean_reversion_t", reverting, hidden=True, **FU),
        fn("Follow-up: t-statistic near a unit root", "mean_reversion_t", persistent, hidden=True, **FU),
        fn("Follow-up: t-statistic of a short path", "mean_reversion_t", short, hidden=True, **FU),
    ]
