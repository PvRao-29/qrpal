import random
from engine.spec import fn

T = {"rtol": 1e-9}


def _voters(rng, n, lo, hi):
    return [round(rng.uniform(lo, hi), 3) for _ in range(n)]


def tests():
    rng = random.Random(13)
    t = [
        fn("Two experts and a coin flipper", "prob_majority_correct", [0.8, 0.8, 0.5], expected=0.8, **T),
        fn("Same shape, p = 0.6", "prob_majority_correct", [0.6, 0.6, 0.5], expected=0.6, **T),
        fn("A single voter", "prob_majority_correct", [0.7], expected=0.7, **T),
        fn("Two coin flippers: a tie is not a majority", "prob_majority_correct", [0.5, 0.5], expected=0.25, **T),
        fn("Three voters at 0.9", "prob_majority_correct", [0.9, 0.9, 0.9], expected=0.972, **T),
        fn("Five coin flippers", "prob_majority_correct", [0.5] * 5, expected=0.5, **T),
        fn("Certain voters", "prob_majority_correct", [1.0, 1.0, 0.0], expected=1.0, **T),
        fn("101 voters at 0.6", "prob_majority_correct", [0.6] * 101, **T),
        fn("Follow-up: two of four coin flips", "prob_exactly", [0.5] * 4, 2, expected=0.375, tag="Follow-up", **T),
        fn("Follow-up: exactly one of two", "prob_exactly", [0.2, 0.5], 1, expected=0.5, tag="Follow-up", **T),
        fn("Follow-up: nobody right", "prob_exactly", [0.3, 0.3, 0.3], 0, expected=0.343, tag="Follow-up", **T),
        fn("Follow-up: k larger than n", "prob_exactly", [0.9, 0.8], 3, expected=0.0, tag="Follow-up", **T),
    ]
    for i, n in enumerate([4, 11]):
        t.append(fn(f"Random voters #{i + 1}", "prob_majority_correct", _voters(rng, n, 0.2, 0.95), hidden=True, **T))
    t.append(fn("201 random voters", "prob_majority_correct", _voters(rng, 201, 0.35, 0.7), hidden=True, **T))
    t.append(fn("1000 random voters (even n)", "prob_majority_correct", _voters(rng, 1000, 0.4, 0.61), hidden=True, **T))
    t.append(fn("2000 random voters", "prob_majority_correct", _voters(rng, 2000, 0.42, 0.59), hidden=True, **T))
    t.append(fn("Follow-up: random voters", "prob_exactly", _voters(rng, 9, 0.1, 0.9), 4, tag="Follow-up", hidden=True, **T))
    t.append(fn("Follow-up: 300 random voters", "prob_exactly", _voters(rng, 300, 0.3, 0.7), 150, tag="Follow-up", hidden=True, **T))
    t.append(fn("Follow-up: 1500 random voters", "prob_exactly", _voters(rng, 1500, 0.2, 0.8), 760, tag="Follow-up", hidden=True, **T))
    return t


def scale(n):
    return fn(f"n={n}", "prob_majority_correct", [0.3 + 0.4 * ((i * 37) % 101) / 100 for i in range(n)])


SCALE = {"sizes": [100, 200, 400, 800, 1600], "label": "n = len(ps)"}
