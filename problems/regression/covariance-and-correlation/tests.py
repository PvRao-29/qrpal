import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up", **T}

FIVE_X = [1, 2, 3, 4, 5]
FIVE_Y = [2, 4, 5, 4, 5]


def _pair(rng, n, slope, noise):
    x = [round(rng.gauss(0, 2), 2) for _ in range(n)]
    y = [round(1.0 + slope * v + rng.gauss(0, noise), 2) for v in x]
    return x, y


def tests():
    rng = random.Random(61)
    t = [
        fn("Five points: covariance", "covariance", FIVE_X, FIVE_Y, expected=1.5, **T),
        fn("Five points: correlation", "correlation", FIVE_X, FIVE_Y, expected=6 / math.sqrt(60), **T),
        fn("Exactly on a falling line", "correlation", [0, 1, 2, 3], [3, 1, -1, -3], expected=-1.0, **T),
        fn("Dependent but uncorrelated", "correlation", [-2, -1, 0, 1, 2], [4, 1, 0, 1, 4], expected=0.0, **T),
        fn("Covariance of a series with itself is its variance", "covariance", [2, 4, 4, 4, 5, 5, 7, 9], [2, 4, 4, 4, 5, 5, 7, 9],
           expected=32 / 7, **T),
        fn("One point", "covariance", [4], [9], expected=None, **T),
        fn("Empty input", "correlation", [], [], expected=None, **T),
        fn("A constant series has covariance zero", "covariance", [1, 2, 3], [7, 7, 7], expected=0.0, **T),
        fn("A constant series has no correlation", "correlation", [1, 2, 3], [7, 7, 7], expected=None, **T),
    ]
    for i, (n, slope, noise) in enumerate([(12, 0.8, 1.0), (200, -0.05, 1.5)]):
        x, y = _pair(rng, n, slope, noise)
        t.append(fn(f"Random series #{i + 1}: covariance", "covariance", x, y, hidden=True, **T))
        t.append(fn(f"Random series #{i + 1}: correlation", "correlation", x, y, hidden=True, **T))
    t += [
        fn("Follow-up: percent and annualised units", "corr_after_affine", 0.3, 100.0, 252.0, expected=0.3, **F),
        fn("Follow-up: short one of the two", "corr_after_affine", 0.3, -1.0, 2.0, expected=-0.3, **F),
        fn("Follow-up: a constant has no correlation", "corr_after_affine", 0.8, 0.0, 2.0, expected=None, **F),
        fn("Follow-up: covariance in percent squared", "cov_after_affine", 1.5, 100.0, 100.0, expected=15000.0, **F),
        fn("Follow-up: covariance after a sign flip", "cov_after_affine", 0.04, -1.0, 0.5, expected=-0.02, **F),
        fn("Follow-up: covariance with a constant", "cov_after_affine", 2.5, 0.0, 3.0, expected=0.0, **F),
    ]
    for i, (sa, sc) in enumerate([(-1, 1), (-1, -1)]):
        a = round(sa * rng.uniform(0.1, 50), 2)
        c = round(sc * rng.uniform(0.1, 50), 2)
        t.append(fn(f"Follow-up: random units #{i + 1}: correlation", "corr_after_affine", round(rng.uniform(-0.95, 0.95), 3), a, c, hidden=True, **F))
        t.append(fn(f"Follow-up: random units #{i + 1}: covariance", "cov_after_affine", round(rng.uniform(-5, 5), 3), a, c, hidden=True, **F))
    return t
