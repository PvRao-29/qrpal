import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(76)
    t = [
        fn("Until the sum passes 1", "expected_draws", 1.0, expected=math.e, **T),
        fn("Until the sum passes 1/2", "expected_draws", 0.5, expected=1.6487212707001282, **T),
        fn("Target 0: the first draw is enough", "expected_draws", 0.0, expected=1.0, **T),
        fn("A small target", "expected_draws", 0.1, **T),
        fn("Follow-up: two uniforms below 1/2", "prob_sum_below", 2, 0.5, expected=0.125, tag="Follow-up", **T),
        fn("Follow-up: two uniforms below 3/2", "prob_sum_below", 2, 1.5, expected=0.875, tag="Follow-up", **T),
        fn("Follow-up: three uniforms below 1", "prob_sum_below", 3, 1.0, expected=1 / 6, tag="Follow-up", **T),
        fn("Follow-up: three uniforms below 2", "prob_sum_below", 3, 2.0, expected=5 / 6, tag="Follow-up", **T),
        fn("Follow-up: the mean is the median", "prob_sum_below", 4, 2.0, expected=0.5, tag="Follow-up", **T),
        fn("Follow-up: five uniforms below 2", "prob_sum_below", 5, 2.0, expected=9 / 40, tag="Follow-up", **T),
        fn("Follow-up: x = 0", "prob_sum_below", 3, 0.0, expected=0.0, tag="Follow-up", **T),
        fn("Follow-up: x = n", "prob_sum_below", 3, 3.0, expected=1.0, tag="Follow-up", **T),
    ]
    for i in range(3):
        t.append(fn(f"Random target #{i + 1}", "expected_draws", round(rng.uniform(0.05, 0.95), 3), hidden=True, **T))
    for i in range(4):
        n = rng.randint(2, 10)
        t.append(fn(f"Follow-up: random n and x #{i + 1}", "prob_sum_below", n, round(rng.uniform(1.0, n - 0.5), 3), tag="Follow-up", hidden=True, **T))
    t.append(fn("Follow-up: lower corner, hidden", "prob_sum_below", 6, 0.731, tag="Follow-up", hidden=True, **T))
    return t
