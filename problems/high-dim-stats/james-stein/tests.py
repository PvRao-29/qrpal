import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}


def _means(rng, p, spread, noise):
    """Observed means: p true means drawn around zero with the given spread, plus N(0, noise) error."""
    theta = [rng.gauss(0, spread) for _ in range(p)]
    return [round(t + rng.gauss(0, noise ** 0.5), 4) for t in theta]


def tests():
    rng = random.Random(1961)
    F = {"tag": "Follow-up"}
    t = [
        # ||x||^2 = 9, p - 2 = 1: factor 8/9
        fn("Three means, length 3", "james_stein", [1, 2, 2], 1.0, expected=[8 / 9, 16 / 9, 16 / 9], **T),
        # ||x||^2 = 25, p - 2 = 3: factor 22/25
        fn("Five means, length 5", "james_stein", [3, 0, 4, 0, 0], 1.0, expected=[2.64, 0.0, 3.52, 0.0, 0.0], **T),
        fn("Noise variance 4", "james_stein", [3, 0, 4, 0, 0], 4.0, expected=[1.56, 0.0, 2.08, 0.0, 0.0], **T),
        fn("No noise: nothing to shrink", "james_stein", [0.5, -1.5, 2.5], 0.0, expected=[0.5, -1.5, 2.5], **T),
        fn("Short vector: the plain factor is negative", "james_stein", [0.1, -0.2, 0.2], 1.0, **T),
        fn("Every mean exactly zero", "james_stein", [0, 0, 0, 0], 1.0, expected=None),
        fn("Exactly on the boundary: factor zero", "james_stein", [1, 0, 0], 1.0, expected=[0.0, 0.0, 0.0], **T),
        fn("Positive part: the short vector goes to zero", "james_stein_plus", [0.1, -0.2, 0.2], 1.0, expected=[0.0, 0.0, 0.0], **T),
        fn("Positive part: same as plain when the factor is positive", "james_stein_plus", [3, 0, 4, 0, 0], 1.0,
           expected=[2.64, 0.0, 3.52, 0.0, 0.0], **T),
        fn("Positive part: every mean zero", "james_stein_plus", [0, 0, 0], 2.0, expected=[0.0, 0.0, 0.0], **T),
        fn("Ten strategy Sharpe ratios", "james_stein_plus", [0.8, -0.3, 1.1, 0.2, 0.5, -0.9, 0.4, 1.6, 0.0, -0.2], 0.25, **T),
    ]
    t += [
        fn("Huge means: the factor is almost 1", "james_stein", [1e8, -2e8, 3e8, 5e7], 1.0, hidden=True, **T),
        fn("Tiny noise", "james_stein_plus", [1e-3, 2e-3, -1e-3, 4e-3], 1e-9, hidden=True, **T),
        fn("Fifty means, mostly noise", "james_stein_plus", _means(rng, 50, 0.3, 1.0), 1.0, hidden=True, **T),
        fn("Fifty means, mostly signal", "james_stein", _means(rng, 50, 5.0, 1.0), 1.0, hidden=True, **T),
        fn("Twenty means, plain, flipped sign", "james_stein", _means(rng, 20, 0.0, 0.2), 1.0, hidden=True, **T),
        fn("Three means, random", "james_stein_plus", _means(rng, 3, 2.0, 1.0), 1.0, hidden=True, **T),
    ]
    t += [
        # mean 1, sum of squared deviations 4, p - 3 = 1: factor 3/4
        fn("Follow-up: towards the grand mean", "james_stein_to_mean", [0, 0, 2, 2], 1.0, expected=[0.25, 0.25, 1.75, 1.75], **F, **T),
        fn("Follow-up: all equal stays put", "james_stein_to_mean", [3.5, 3.5, 3.5, 3.5, 3.5], 1.0, expected=[3.5] * 5, **F, **T),
        # mean 10, deviations (-1, 1, 0, 0, 0), sum 2 < (p - 3) sigma2 = 2 * 1.5: everything goes to the mean
        fn("Follow-up: deviations within the noise collapse to the mean", "james_stein_to_mean", [9, 11, 10, 10, 10], 1.5,
           expected=[10.0] * 5, **F, **T),
        fn("Follow-up: batting-average style data", "james_stein_to_mean",
           [0.4, 0.378, 0.356, 0.333, 0.311, 0.311, 0.289, 0.267, 0.244, 0.244, 0.222, 0.222], 0.0044, **F, **T),
        fn("Follow-up: a far-off level, fifty means", "james_stein_to_mean", [v + 100 for v in _means(rng, 50, 1.0, 1.0)], 1.0,
           hidden=True, **F, **T),
        fn("Follow-up: four means", "james_stein_to_mean", _means(rng, 4, 1.0, 0.5), 0.5, hidden=True, **F, **T),
    ]
    return t
