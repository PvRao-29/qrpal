import math
import random
from fractions import Fraction
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 0}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-12}


def tests():
    rng = random.Random(1514)
    t = [
        fn("One type", "variance_draws", 1, expected=0.0, **T),
        fn("Two types", "variance_draws", 2, expected=2.0, **T),
        fn("A die", "variance_draws", 6, expected=38.99, **T),
        fn("Done by n draws", "prob_done_by", 3, 3, expected=2 / 9, **T),
        fn("A die, ten rolls", "prob_done_by", 6, 10, **T),
        fn("Not enough draws", "prob_done_by", 6, 5, expected=0.0, **T),
        fn("One type, zero draws", "prob_done_by", 1, 0, expected=0.0, **T),
        fn("One type, one draw", "prob_done_by", 1, 1, expected=1.0, **T),
        fn("Two types, m draws", "prob_done_by", 2, 7, expected=1 - 2 / 2 ** 7, **T),
        fn("Done exactly at the third draw", "prob_done_at", 3, 3, expected=2 / 9, **T),
        fn("A die, finished at roll ten", "prob_done_at", 6, 10, **T),
    ]
    t.append(fn("Variance, random n", "variance_draws", rng.randint(100, 5000), hidden=True, **T))
    t.append(fn("Variance, a million types", "variance_draws", 10 ** 6, hidden=True, **T))
    t.append(fn("200 types in 200 draws", "prob_done_by", 200, 200, expected=float(Fraction(math.factorial(200), 200 ** 200)), hidden=True, **T))
    t.append(fn("100 types, 400 draws", "prob_done_by", 100, 400, hidden=True, **T))
    t.append(fn("150 types, 1500 draws", "prob_done_by", 150, 1500, hidden=True, **T))
    t.append(fn("50 types, 5000 draws", "prob_done_by", 50, 5000, hidden=True, **T))
    t.append(fn("Finished at a random draw", "prob_done_at", rng.randint(30, 120), rng.randint(300, 900), hidden=True, **T))
    t.append(fn("200 types, finished at draw 250", "prob_done_at", 200, 250, hidden=True, **T))
    t += [
        fn("Follow-up: two fair types", "variance_unequal", [0.5, 0.5], expected=2.0, **F),
        fn("Follow-up: one type", "variance_unequal", [1.0], expected=0.0, **F),
        fn("Follow-up: a quarter and three quarters", "variance_unequal", [0.25, 0.75], **F),
        fn("Follow-up: equal six", "variance_unequal", [1 / 6] * 6, expected=38.99, **F),
    ]
    for i in range(2):
        r = rng.randint(4, 12)
        w = [rng.uniform(1, 6) for _ in range(r)]
        s = sum(w)
        t.append(fn(f"Follow-up: random weights #{i + 1}", "variance_unequal", [x / s for x in w], hidden=True, **F))
    t.append(fn("Follow-up: two dice totals", "variance_unequal",
                [k / 36 for k in (1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1)], hidden=True, **F))
    return t
