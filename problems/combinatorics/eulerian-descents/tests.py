import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 0}
M = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(1517)
    t = [
        fn("Three, one descent", "eulerian", 3, 1, expected=4),
        fn("Four, one descent", "eulerian", 4, 1, expected=11),
        fn("Ten, four descents", "eulerian", 10, 4, expected=1310354),
        fn("Sorted only", "eulerian", 7, 0, expected=1),
        fn("Reversed only", "eulerian", 7, 6, expected=1),
        fn("Too many descents", "eulerian", 5, 5, expected=0),
        fn("Empty permutation", "eulerian", 0, 0, expected=1),
        fn("One descent: 2^n - n - 1", "eulerian", 12, 1, expected=2 ** 12 - 13),
        fn("P(at most 1), four items", "prob_at_most_descents", 4, 1, expected=0.5, **T),
        fn("P(at most 0)", "prob_at_most_descents", 6, 0, expected=1 / 720, **T),
        fn("P(at most 3), nine items", "prob_at_most_descents", 9, 3, **T),
        fn("Mean and variance, two items", "descent_mean_var", 2, expected=[0.5, 0.25], **M),
        fn("Mean and variance, one item", "descent_mean_var", 1, expected=[0.0, 0.0], **M),
        fn("Mean and variance, three items", "descent_mean_var", 3, expected=[1.0, 1 / 3], **M),
    ]
    for i in range(2):
        n = rng.randint(20, 120)
        t.append(fn(f"Random Eulerian #{i + 1}", "eulerian", n, rng.randint(0, n - 1), hidden=True))
    t.append(fn("500 items, 250 descents", "eulerian", 500, 250, hidden=True))
    t.append(fn("Lower tail, 300 items", "prob_at_most_descents", 300, 120, hidden=True, **T))
    t.append(fn("Random tail", "prob_at_most_descents", rng.randint(30, 200), rng.randint(5, 25), hidden=True, **T))
    t.append(fn("Far tail", "prob_at_most_descents", 150, 3, hidden=True, **T))
    t.append(fn("Mean and variance, random n", "descent_mean_var", rng.randint(10, 60), hidden=True, **M))
    t.append(fn("Mean and variance, a billion", "descent_mean_var", 10 ** 9, hidden=True, **M))
    t += [
        fn("Follow-up: three, one excedance", "count_excedances", 3, 1, expected=4, **F),
        fn("Follow-up: the identity", "count_excedances", 5, 0, expected=1, **F),
        fn("Follow-up: four, two excedances", "count_excedances", 4, 2, expected=11, **F),
        fn("Follow-up: n - 1 excedances", "count_excedances", 6, 5, expected=1, **F),   # only i -> i+1, n -> 1
        fn("Follow-up: random", "count_excedances", rng.randint(30, 200), rng.randint(1, 25), hidden=True, **F),
    ]
    return t
