import math
import random
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-6, "atol": 1e-9}

STEP_X, STEP_Y = [1, 2, 3, 4], [1, 1, 5, 5]
TRI_X, TRI_Y = [1, 2, 3], [1, 2, 6]
DUP_X, DUP_Y = [2, 1, 2, 1], [4, 0, 6, 2]        # two distinct x values, unsorted


def _wave(rng, n, noise, levels=None):
    """A smooth signal plus noise. With `levels`, x takes only that many distinct values."""
    if levels:
        x = [round(rng.randrange(levels) * 0.25 - 1.0, 2) for _ in range(n)]
    else:
        x = [round(rng.uniform(-3, 3), 2) for _ in range(n)]
    y = [round(math.sin(1.5 * v) + 0.3 * v + rng.gauss(0, noise), 3) for v in x]
    return x, y


def _queries(rng, m):
    """New points with three decimals, never ending in 0 or 5: they cannot coincide with a midpoint of two
    two-decimal x values, so no query sits on a threshold."""
    out = []
    while len(out) < m:
        k = rng.randint(-3500, 3500)
        if k % 5:
            out.append(k / 1000)
    return out


def tests():
    t = [
        fn("Zero rounds: the mean of y", "boost_predict", STEP_X, STEP_Y, 0, 0.5, [0, 10], expected=[3.0, 3.0], **T),
        fn("One round at half speed", "boost_predict", STEP_X, STEP_Y, 1, 0.5, [0, 2.5, 10], expected=[2.0, 4.0, 4.0], **T),
        fn("One full step fits a perfect step", "boost_predict", STEP_X, STEP_Y, 1, 1.0, [2, 3], expected=[1.0, 5.0], **T),
        fn("Two rounds, two different splits", "boost_predict", TRI_X, TRI_Y, 2, 1.0, [1, 2, 3], expected=[1.0, 1.75, 6.25], **T),
        fn("New points between and beyond the training rows", "boost_predict", TRI_X, TRI_Y, 2, 1.0, [0, 1.5, 2.5, 9],
           expected=[1.0, 1.75, 6.25, 6.25], **T),
        fn("Unsorted rows with repeated x", "boost_predict", DUP_X, DUP_Y, 2, 0.5, [1, 2, 1.5], expected=[1.5, 4.5, 4.5], **T),
        fn("No split exists: stay at the mean", "boost_predict", [4, 4, 4], [1, 2, 6], 3, 0.3, [0, 4, 9], expected=[3.0, 3.0, 3.0], **T),
        fn("A single training row", "boost_predict", [5], [2], 2, 0.5, [5, 6], expected=[2.0, 2.0], **T),
        # residuals (-1, 2, -1): thresholds 1.5 and 2.5 both leave SSE 4.5; the smaller one gives stump -1 | 0.5
        fn("An exact tie goes to the smaller threshold", "boost_predict", [1, 2, 3], [0, 3, 0], 1, 1.0, [1, 2, 3], expected=[0.0, 1.5, 1.5], **T),
        fn("Curve: a perfect step shrinks geometrically", "training_mse_path", STEP_X, STEP_Y, 3, 0.5, expected=[4.0, 1.0, 0.25, 0.0625], **FU),
        fn("Curve: two rounds, two splits", "training_mse_path", TRI_X, TRI_Y, 2, 1.0, expected=[14 / 3, 1 / 6, 1 / 24], **FU),
        fn("Curve: repeated x leaves noise that no stump can fit", "training_mse_path", DUP_X, DUP_Y, 2, 0.5, expected=[5.0, 2.0, 1.25], **FU),
        fn("Curve: no split exists", "training_mse_path", [4, 4, 4], [1, 2, 6], 3, 0.3, expected=[14 / 3] * 4, **FU),
    ]
    # Each hidden case has its own seed, chosen (offline) so that in every round the best split beats the
    # runner-up by a margin many orders of magnitude above floating-point noise.
    cases = [(1010, "8 rows, 3 rounds", 8, 0.3, None, 3, 0.5),
             (1021, "20 rows, 10 rounds", 20, 0.5, None, 10, 0.3),
             (1031, "30 rows on 7 distinct x values", 30, 0.5, 7, 15, 0.1),
             (1052, "50 rows, 40 full steps", 50, 0.4, None, 40, 1.0),
             (1200, "200 rows, 100 rounds", 200, 0.6, None, 100, 0.1)]
    for seed, name, n, noise, levels, rounds, lr in cases:
        rng = random.Random(seed)
        x, y = _wave(rng, n, noise, levels)
        t.append(fn(f"Random data: {name}", "boost_predict", x, y, rounds, lr, _queries(rng, 12), hidden=True, **T))
    curves = [(1030, "30 rows on 7 distinct x values", 30, 0.5, 7, 15, 0.1),
              (1051, "50 rows, 40 full steps", 50, 0.4, None, 40, 1.0)]
    for seed, name, n, noise, levels, rounds, lr in curves:
        x, y = _wave(random.Random(seed), n, noise, levels)
        t.append(fn(f"Curve: {name}", "training_mse_path", x, y, rounds, lr, hidden=True, **FU))
    # integer x: thresholds are exact halves, so queries placed on them test the "goes right" rule
    rng = random.Random(77)
    x = [rng.randint(0, 9) for _ in range(14)]
    y = [round(0.4 * v + rng.gauss(0, 1), 2) for v in x]
    t.append(fn("Integer x, queries exactly on thresholds", "boost_predict", x, y, 6, 0.5, [v + 0.5 for v in range(-1, 10)] + [0, 3, 9],
                hidden=True, **T))
    t.append(fn("An exact tie, then a second round", "boost_predict", [1, 2, 3], [0, 3, 0], 2, 1.0, [1, 2, 3, 2.5], expected=[0.75, 2.25, 0.0, 0.0],
                hidden=True, **T))
    rng = random.Random(3000)
    x, y = _wave(rng, 2000, 1.0)
    t.append(fn("2,000 rows, 200 rounds (needs O(n) per round)", "boost_predict", x, y, 200, 0.05, _queries(rng, 40), hidden=True, **T))
    x, y = _wave(random.Random(3003), 2000, 1.0)
    t.append(fn("Curve: 2,000 rows, 200 rounds (needs O(n) per round)", "training_mse_path", x, y, 200, 0.1, hidden=True, **FU))
    return t
