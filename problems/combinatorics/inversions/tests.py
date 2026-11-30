import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 0}


def tests():
    rng = random.Random(1515)
    t = [
        fn("Four items, two inversions", "inversion_count", 4, 2, expected=5),
        fn("Four items, the reversal", "inversion_count", 4, 6, expected=1),
        fn("Ten items, five inversions", "inversion_count", 10, 5, expected=1068),
        fn("Too many inversions", "inversion_count", 4, 7, expected=0),
        fn("One adjacent swap", "inversion_count", 9, 1, expected=8),
        fn("Empty permutation", "inversion_count", 0, 0, expected=1),
        fn("P(at most 1), four items", "prob_at_most_inversions", 4, 1, expected=1 / 6, **T),
        fn("P(at most 0)", "prob_at_most_inversions", 5, 0, expected=1 / 120, **T),
        fn("P(at most everything)", "prob_at_most_inversions", 5, 10, expected=1.0, **T),
        fn("P(at most the middle), six items", "prob_at_most_inversions", 6, 7, **T),
        fn("Mean and variance, three items", "inversion_mean_var", 3, expected=[1.5, 11 / 12], **T),
        fn("Mean and variance, ten items", "inversion_mean_var", 10, **T),
    ]
    for i in range(2):
        n = rng.randint(15, 80)
        t.append(fn(f"Random count #{i + 1}", "inversion_count", n, rng.randint(0, n * (n - 1) // 2), hidden=True))
    t.append(fn("Middle of 120 items", "inversion_count", 120, 3570, hidden=True))
    t.append(fn("Symmetric tail of 150 items", "inversion_count", 150, 150 * 149 // 2 - 40, hidden=True))
    t.append(fn("Lower tail of 150 items", "prob_at_most_inversions", 150, 30, hidden=True, **T))
    t.append(fn("A 1% tail, 60 items", "prob_at_most_inversions", 60, 700, hidden=True, **T))
    t.append(fn("Random tail", "prob_at_most_inversions", rng.randint(20, 100), rng.randint(50, 800), hidden=True, **T))
    t.append(fn("200 items, near the median", "prob_at_most_inversions", 200, 9900, hidden=True, **T))
    t.append(fn("Mean and variance, random n", "inversion_mean_var", rng.randint(20, 60), hidden=True, **T))
    t.append(fn("Mean and variance, a million", "inversion_mean_var", 10 ** 6, hidden=True, **T))
    return t
