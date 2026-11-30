import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-15}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-15}


def _ar1(rng, n, phi, sd=1.0, digits=4):
    x, out = rng.gauss(0, sd / math.sqrt(1 - phi * phi)), []
    for _ in range(n):
        x = phi * x + rng.gauss(0, sd)
        out.append(round(x, digits))
    return out


def tests():
    rng = random.Random(8506)
    small = [0.4, -0.2, 0.1, 0.5, 0.3, -0.6]
    ar = _ar1(rng, 30, 0.7)
    ar_long = _ar1(rng, 300, 0.5)
    neg = _ar1(rng, 25, -0.5)
    big = _ar1(rng, 1000, 0.9, digits=3)
    t = [
        # x = (1, -1): the two resampled values agree with probability p/2
        fn("Two values", "sb_variance", [1, -1], 0.3, expected=0.15, **T),
        fn("p = 1 is the i.i.d. bootstrap", "sb_variance", [1, 2, 3, 4, 5], 1.0, expected=0.4, **T),
        # circular autocovariances 1.25, -0.25, -0.75, -0.25
        fn("Four values, mean block length 2", "sb_variance", [1, 2, 3, 4], 0.5, expected=0.21484375, **T),
        fn("One value", "sb_variance", [3.5], 0.2, expected=0.0, **T),
        fn("Empty series", "sb_variance", [], 0.5, expected=None),
        fn("Six returns, mean block length 4", "sb_variance", small, 0.25, **T),
        fn("Very long blocks", "sb_variance", small, 0.01, **T),
        fn("AR(1) path, mean block length 5", "sb_variance", ar, 0.2, hidden=True, **T),
        fn("Mean-reverting path, mean block length 3", "sb_variance", neg, 1 / 3, hidden=True, **T),
        fn("300 values, mean block length 10", "sb_variance", ar_long, 0.1, hidden=True, **T),
        fn("A thousand persistent values, mean block length 50", "sb_variance", big, 0.02, hidden=True, **T),
        fn("Six values, almost no restarts", "sb_variance", [1.0, 0.5, -0.5, 2.0, -1.0, 0.0], 0.001, hidden=True, **T),
    ]
    t += [
        fn("Follow-up: white noise is always captured", "sb_capture_ratio", 0.0, 0.3, expected=1.0, **F),
        fn("Follow-up: single draws capture (1 - phi)/(1 + phi)", "sb_capture_ratio", 0.5, 1.0, expected=1 / 3, **F),
        # q phi = 0.25: (1.25 / 0.75) (0.5 / 1.5)
        fn("Follow-up: phi = 0.5, mean block length 2", "sb_capture_ratio", 0.5, 0.5, expected=5 / 9, **F),
        fn("Follow-up: mean-reverting series", "sb_capture_ratio", -0.4, 0.2, **F),
        fn("Follow-up: persistent, long blocks", "sb_capture_ratio", 0.95, 0.01, hidden=True, **F),
        fn("Follow-up: random phi and p", "sb_capture_ratio", round(rng.uniform(0, 0.95), 4), round(rng.uniform(0.02, 1), 4),
           hidden=True, **F),
        fn("Follow-up: block length to capture 5/9 at phi = 0.5", "sb_mean_block_for", 0.5, 5 / 9, expected=2.0, **F),
        fn("Follow-up: 80% at phi = 0.6", "sb_mean_block_for", 0.6, 0.8, expected=7.875, **F),
        fn("Follow-up: already captured by single draws", "sb_mean_block_for", 0.5, 0.2, expected=1.0, **F),
        fn("Follow-up: all of it is out of reach", "sb_mean_block_for", 0.5, 1.0, expected=None, tag="Follow-up"),
        fn("Follow-up: 95% at phi = 0.9", "sb_mean_block_for", 0.9, 0.95, hidden=True, **F),
        fn("Follow-up: nearly all, very persistent", "sb_mean_block_for", 0.999, 0.999999, hidden=True, **F),
        fn("Follow-up: random target", "sb_mean_block_for", round(rng.uniform(0.1, 0.95), 4), round(rng.uniform(0.5, 0.99), 4),
           hidden=True, **F),
    ]
    return t
