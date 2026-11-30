import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up", **T}


def _valid_triple(rng, margin):
    """A random correlation triple that is comfortably inside the feasible region."""
    r1 = round(rng.uniform(-0.95, 0.95), 3)
    r2 = round(rng.uniform(-0.95, 0.95), 3)
    w = math.sqrt((1 - r1 * r1) * (1 - r2 * r2))
    r12 = round(r1 * r2 + rng.uniform(-margin, margin) * w, 3)
    return r1, r2, r12


def tests():
    rng = random.Random(55)
    t = [
        fn("Uncorrelated regressors", "r2_both", 0.5, 0.5, 0.0, expected=0.5, **T),
        fn("Overlapping information", "r2_both", 0.5, 0.5, 0.5, expected=1 / 3, **T),
        fn("Negatively correlated regressors", "r2_both", 0.5, 0.5, -0.5, expected=1.0, **T),
        fn("A 3-4-5 triangle", "r2_both", 0.6, 0.8, 0.0, expected=1.0, **T),
        fn("x2 is useless alone but still helps", "r2_both", 0.5, 0.0, 0.5, expected=1 / 3, **T),
        fn("Just inside the feasible range", "r2_both", 0.9, 0.8, 0.46, expected=0.7876 / 0.7884, **T),
        fn("Just below the feasible range", "r2_both", 0.9, 0.8, 0.45, expected=None, **T),
        fn("Just above the feasible range", "r2_both", 0.9, 0.8, 0.99, expected=None, **T),
        fn("Identical regressors", "r2_both", 0.5, 0.5, 1.0, expected=None, **T),
    ]
    for i in range(3):
        t.append(fn(f"Random valid triple #{i + 1}", "r2_both", *_valid_triple(rng, 0.9), hidden=True, **T))
    r1, r2 = 0.7, -0.6
    w = math.sqrt((1 - r1 * r1) * (1 - r2 * r2))
    t.append(fn("An impossible triple", "r2_both", r1, r2, round(r1 * r2 + 1.2 * w, 3), hidden=True, **T))
    t.append(fn("Opposite regressors", "r2_both", 0.4, -0.4, -1.0, hidden=True, **T))
    t += [
        fn("Follow-up: equal correlations", "r2_bounds", 0.5, 0.5, expected=[0.25, 1.0], **F),
        fn("Follow-up: opposite signs", "r2_bounds", -0.3, 0.7, expected=[0.49, 1.0], **F),
        fn("Follow-up: two weak predictors", "r2_bounds", 0.1, 0.2, expected=[0.04, 1.0], **F),
    ]
    for i, (lo1, hi1, lo2, hi2) in enumerate([(0.05, 0.5, 0.05, 0.5), (0.3, 0.95, 0.05, 0.6), (0.5, 0.95, 0.5, 0.95)]):
        t.append(fn(f"Follow-up: random pair #{i + 1}", "r2_bounds", round(rng.choice([-1, 1]) * rng.uniform(lo1, hi1), 3),
                    round(rng.choice([-1, 1]) * rng.uniform(lo2, hi2), 3), hidden=True, **F))
    return t
