import math
import random
from fractions import Fraction
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 0}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 0}


def _prisoners(n, m):          # m >= n/2: at most one cycle can be longer than m
    return float(1 - sum(Fraction(1, L) for L in range(m + 1, n + 1)))


def tests():
    rng = random.Random(1513)
    t = [
        fn("Three cards, one cycle", "prob_k_cycles", 3, 1, expected=1 / 3, **T),
        fn("Three cards, two cycles", "prob_k_cycles", 3, 2, expected=0.5, **T),
        fn("Four cards, two cycles", "prob_k_cycles", 4, 2, expected=11 / 24, **T),
        fn("All fixed points", "prob_k_cycles", 6, 6, expected=1 / 720, **T),
        fn("Impossible", "prob_k_cycles", 5, 0, expected=0.0, **T),
        fn("Records: three cards, two records", "prob_k_records", 3, 2, expected=0.5, **T),
        fn("Records: one record", "prob_k_records", 7, 1, expected=1 / 7, **T),       # n must come first
        fn("Mean and variance, three cards", "cycle_mean_var", 3, expected=[11 / 6, 11 / 6 - 49 / 36], **T),
        fn("Mean and variance, one card", "cycle_mean_var", 1, expected=[1.0, 0.0], **T),
    ]
    for i in range(2):
        n = rng.randint(20, 120)
        t.append(fn(f"Random cycles #{i + 1}", "prob_k_cycles", n, rng.randint(1, 6), hidden=True, **T))
    t.append(fn("500 cards, 7 cycles", "prob_k_cycles", 500, 7, hidden=True, **T))
    t.append(fn("500 cards, 40 cycles", "prob_k_cycles", 500, 40, hidden=True, **T))
    t.append(fn("150 cards, 100 cycles (tiny)", "prob_k_cycles", 150, 100, hidden=True, **T))
    t.append(fn("Records, 300 cards", "prob_k_records", 300, 9, hidden=True, **T))
    t.append(fn("Mean and variance, 500 cards", "cycle_mean_var", 500, hidden=True, **T))
    t.append(fn("Mean and variance, a million cards", "cycle_mean_var", 10 ** 6, hidden=True, **T))
    t += [
        fn("Follow-up: involutions of four", "prob_longest_at_most", 4, 2, expected=10 / 24, **F),
        fn("Follow-up: only the identity", "prob_longest_at_most", 3, 1, expected=1 / 6, **F),
        fn("Follow-up: no restriction", "prob_longest_at_most", 5, 5, expected=1.0, **F),
        fn("Follow-up: 100 prisoners", "prob_longest_at_most", 100, 50, expected=_prisoners(100, 50), **F),
        fn("Follow-up: empty permutation", "prob_longest_at_most", 0, 3, expected=1.0, **F),
        fn("Follow-up: forty cards, cycles of at most 3", "prob_longest_at_most", 40, 3, **F),
        fn("Follow-up: random", "prob_longest_at_most", rng.randint(50, 400), rng.randint(2, 30), hidden=True, **F),
        fn("Follow-up: 1000 prisoners", "prob_longest_at_most", 1000, 500, expected=_prisoners(1000, 500),
           hidden=True, **F),
        fn("Follow-up: a million, at most 600,000", "prob_longest_at_most", 10 ** 6, 600000, hidden=True, **F),
        fn("Follow-up: short cycles only", "prob_longest_at_most", 800, 12, hidden=True, **F),
        fn("Follow-up: 1000 cards, cycles of at most 10", "prob_longest_at_most", 1000, 10, hidden=True, **F),
        fn("Follow-up: 3000 cards, cycles of at most 60", "prob_longest_at_most", 3000, 60, hidden=True, **F),
    ]
    return t
