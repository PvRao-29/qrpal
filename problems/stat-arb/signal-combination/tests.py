import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}

ICS = [0.04, 0.03, 0.02]
C3 = [[1, 0.5, 0.2], [0.5, 1, 0.3], [0.2, 0.3, 1]]


def world(rng, k, n_factors):
    """A consistent set: signals load on a few common factors plus noise; the return loads on the signals."""
    L = [[rng.gauss(0, 0.7) for _ in range(n_factors)] for _ in range(k)]
    raw = [[sum(a * b for a, b in zip(L[i], L[j])) + (1.0 if i == j else 0.0) for j in range(k)] for i in range(k)]
    d = [math.sqrt(raw[i][i]) for i in range(k)]
    corr = [[round(raw[i][j] / (d[i] * d[j]), 4) if i != j else 1.0 for j in range(k)] for i in range(k)]
    ics = [round(rng.uniform(-0.01, 0.05), 4) for _ in range(k)]
    return ics, corr


def tests():
    rng = random.Random(9512)
    w5, w8, w8b = world(rng, 5, 2), world(rng, 8, 3), world(rng, 8, 1)
    return [
        fn("Worked example", "combined_ic", ICS, C3, **T),
        fn("Worked example: weights", "combo_weights", ICS, C3, **T),
        fn("Worked example: equal weights", "equal_weight_ic", ICS, C3, **T),
        fn("Uncorrelated signals add in quadrature", "combined_ic", [0.03, 0.04], [[1, 0], [0, 1]], expected=0.05, **T),
        fn("Two equal signals, correlation 0.5", "combined_ic", [0.03, 0.03], [[1, 0.5], [0.5, 1]], expected=0.03 * math.sqrt(4 / 3), **T),
        fn("Equal weights are optimal for twin signals", "equal_weight_ic", [0.03, 0.03], [[1, 0.5], [0.5, 1]], expected=0.03 * math.sqrt(4 / 3), **T),
        fn("A useless signal that helps", "combined_ic", [0.05, 0.0], [[1, 0.6], [0.6, 1]], expected=0.0625, **T),
        fn("...by being shorted", "combo_weights", [0.05, 0.0], [[1, 0.6], [0.6, 1]], expected=[1.25, -0.75], **T),
        fn("A single signal", "combo_weights", [-0.02], [[1]], expected=[-1.0], **T),
        fn("A duplicated signal: singular", "combined_ic", [0.05, 0.05], [[1, 1], [1, 1]], expected=None),
        fn("Impossible inputs", "combined_ic", [0.9, 0.9], [[1, -0.5], [-0.5, 1]], expected=None),
        fn("No information", "combo_weights", [0.0, 0.0], [[1, 0.2], [0.2, 1]], expected=None),
        fn("Opposite signals cancel", "equal_weight_ic", [0.02, -0.02], [[1, -1], [-1, 1]], expected=None),
        fn("Five signals", "combined_ic", *w5, **T),
        fn("Five signals: weights", "combo_weights", *w5, **T),
        fn("Eight signals, hidden", "combined_ic", *w8, hidden=True, **T),
        fn("Eight signals: weights, hidden", "combo_weights", *w8, hidden=True, **T),
        fn("Eight signals: equal weights, hidden", "equal_weight_ic", *w8, hidden=True, **T),
        fn("Eight signals on one factor, hidden", "combo_weights", *w8b, hidden=True, **T),
    ]
