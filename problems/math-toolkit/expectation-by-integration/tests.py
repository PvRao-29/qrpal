import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}


def _staircase(rng, m):
    """A random staircase survival curve with m steps: times on a quarter grid, levels in thousandths."""
    times = [0.0] + sorted(rng.sample([k / 4 for k in range(1, 81)], m))
    start = rng.choice([1000, 1000, 850])
    levels = sorted(rng.sample(range(1, start), m - 1), reverse=True)
    return times, [start / 1000] + [v / 1000 for v in levels] + [0.0]


def tests():
    rng = random.Random(109)
    t = [
        fn("Max with the midpoint", "uniform_expected_max", 0.5, expected=0.625, **T),
        fn("Max with a floor below the range", "uniform_expected_max", -1.0, expected=0.5, **T),
        fn("Max with a floor above the range", "uniform_expected_max", 2.0, expected=2.0, **T),
        fn("Max with a floor of zero", "uniform_expected_max", 0.0, expected=0.5, **T),
        fn("Max with a floor of one", "uniform_expected_max", 1.0, expected=1.0, **T),
        fn("Distance to the midpoint", "uniform_expected_abs", 0.5, expected=0.25, **T),
        fn("Distance to an end", "uniform_expected_abs", 0.0, expected=0.5, **T),
        fn("Distance to a point outside", "uniform_expected_abs", 3.0, expected=2.5, **T),
        fn("Distance to a point below", "uniform_expected_abs", -0.5, expected=1.0, **T),
        fn("Distance to 0.2", "uniform_expected_abs", 0.2, expected=0.34, **T),
        fn("Exponential capped at its mean", "exp_expected_min", 1.0, 1.0, expected=1 - math.exp(-1), **T),
        fn("Cap of zero", "exp_expected_min", 2.0, 0.0, expected=0.0, **T),
        fn("A cap far in the tail", "exp_expected_min", 4.0, 50.0, expected=0.25, **T),
    ]
    for i in range(3):
        t.append(fn(f"Random floor inside the range #{i + 1}", "uniform_expected_max", round(rng.uniform(0.05, 0.95), 3),
                    hidden=True, **T))
    for i in range(3):
        t.append(fn(f"Random point inside the range #{i + 1}", "uniform_expected_abs", round(rng.uniform(0.05, 0.95), 3),
                    hidden=True, **T))
    t.append(fn("Random point outside the range", "uniform_expected_abs", round(rng.uniform(1.2, 9), 3), hidden=True, **T))
    for i in range(3):
        lam = round(rng.uniform(0.1, 5), 3)
        t.append(fn(f"Random rate and cap #{i + 1}", "exp_expected_min", lam, round(rng.uniform(0.2, 3) / lam, 3),
                    hidden=True, **T))

    t += [
        fn("Follow-up: a fair three-sided die", "expected_from_survival", [0, 1, 2, 3], [1, 2 / 3, 1 / 3, 0],
           expected=2.0, **T, **F),
        fn("Follow-up: an atom at zero", "expected_from_survival", [0, 10], [0.25, 0], expected=2.5, **T, **F),
        fn("Follow-up: a constant", "expected_from_survival", [0, 7.5], [1, 0], expected=7.5, **T, **F),
        fn("Follow-up: uneven steps", "expected_from_survival", [0, 0.5, 2, 6], [1, 0.5, 0.1, 0], expected=1.65, **T, **F),
    ]
    for i, m in enumerate([3, 8, 40]):
        times, surv = _staircase(rng, m)
        t.append(fn(f"Follow-up: random staircase #{i + 1}", "expected_from_survival", times, surv, hidden=True, **T, **F))
    t.append(fn("Follow-up: geometric lifetime", "expected_from_survival", list(range(0, 201)),
                [0.9 ** k for k in range(200)] + [0.0], hidden=True, **T, **F))
    return t
