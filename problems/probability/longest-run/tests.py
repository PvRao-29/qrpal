import math
import random
from fractions import Fraction
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 0.0}       # relative accuracy only: tiny answers must be right too

# Conroy's exact value of p_100 for r = 10, alpha = 1/6
CONROY = Fraction(2138428277869029245997109282919411017852189744280011307296262359092389,
                  1701350582031434651293464237390775574315478412689986644643416579087232139264)


def tests():
    rng = random.Random(18)
    t = [
        fn("Three sixes in five rolls", "prob_run", 5, 3, 1 / 6, expected=1 / 81, **T),
        fn("Three sixes in six rolls", "prob_run", 6, 3, 1 / 6, expected=7 / 432, **T),
        fn("Ten sixes in a hundred rolls", "prob_run", 100, 10, 1 / 6, expected=float(CONROY), **T),
        fn("Five heads in twenty flips", "prob_run", 20, 5, 0.5, expected=32751 / 131072, **T),
        fn("A tiny answer", "prob_run", 60, 40, 0.1, expected=1.9e-39, **T),
        fn("A run of one is any success", "prob_run", 4, 1, 0.5, expected=15 / 16, **T),
        fn("Run longer than the sequence", "prob_run", 4, 5, 0.5, expected=0.0, **T),
        fn("Certain success", "prob_run", 10, 10, 1.0, expected=1.0, **T),
        fn("Success impossible", "prob_run", 10, 2, 0.0, expected=0.0, **T),
        fn("Follow-up: one trial", "expected_longest_run", 1, 0.3, expected=0.3, tag="Follow-up", **T),
        fn("Follow-up: three fair flips", "expected_longest_run", 3, 0.5, expected=11 / 8, tag="Follow-up", **T),
        fn("Follow-up: ten fair flips", "expected_longest_run", 10, 0.5, expected=1433 / 512, tag="Follow-up", **T),
        fn("Follow-up: every trial succeeds", "expected_longest_run", 5, 1.0, expected=5.0, tag="Follow-up", **T),
    ]
    for i in range(2):
        n, p = rng.randint(30, 400), round(rng.uniform(0.2, 0.7), 3)
        # pick r so that the answer is neither tiny nor nearly 1: about n (1 - p) p^r between 0.2 and 1.5
        r = max(2, round(math.log(n * (1 - p) / rng.uniform(0.2, 1.5)) / math.log(1 / p)))
        t.append(fn(f"Random n, r and p #{i + 1}", "prob_run", n, r, p, hidden=True, **T))
    t.append(fn("A very small probability", "prob_run", 300, 150, 0.3, hidden=True, **T))
    t.append(fn("A long sequence", "prob_run", 100000, 20, 0.5, hidden=True, **T))
    t.append(fn("Follow-up: random n and p", "expected_longest_run", rng.randint(30, 300), round(rng.uniform(0.2, 0.8), 3),
                tag="Follow-up", hidden=True, **T))
    t.append(fn("Follow-up: 1500 trials", "expected_longest_run", 1500, 0.8, tag="Follow-up", hidden=True, **T))
    # last, so that a slow method still gets every other test graded before it runs out of time
    t.append(fn("A long sequence and a long run", "prob_run", 100000, 20000, 0.9999, hidden=True, **T))
    return t


def scale(n):
    # the run length grows with n, so an O(n * r) method shows up as quadratic
    return fn(f"n={n}", "prob_run", n, n // 10, 0.9995)


SCALE = {"sizes": [2000, 4000, 8000, 16000, 32000, 64000], "label": "n = number of trials (r = n / 10)"}
