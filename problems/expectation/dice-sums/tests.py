import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-12}

THREE_D6 = [1, 3, 6, 10, 15, 21, 25, 27, 27, 25, 21, 15, 10, 6, 3, 1]                       # ways out of 216
FIVE_D6 = [1, 5, 15, 35, 70, 126, 205, 305, 420, 540, 651, 735, 780,
           780, 735, 651, 540, 420, 305, 205, 126, 70, 35, 15, 5, 1]                        # ways out of 7776


def tests():
    rng = random.Random(27)
    t = [
        fn("One d6", "sum_distribution", 1, 6, expected=[1 / 6] * 6, **T),
        fn("Two d6", "sum_distribution", 2, 6, expected=[k / 36 for k in (1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1)], **T),
        fn("Three two-sided dice", "sum_distribution", 3, 2, expected=[1 / 8, 3 / 8, 3 / 8, 1 / 8], **T),
        fn("Three d6: a total of 14 has probability 15/216", "sum_distribution", 3, 6, expected=[c / 216 for c in THREE_D6], **T),
        fn("Five d6: a total of 14 has probability 540/7776", "sum_distribution", 5, 6, expected=[c / 7776 for c in FIVE_D6], **T),
        fn("One-sided dice", "sum_distribution", 4, 1, expected=[1.0], **T),
        fn("Follow-up: two d6", "sum_mean_variance", 2, 6, expected=[7.0, 35 / 6], **F),
        fn("Follow-up: one d6", "sum_mean_variance", 1, 6, expected=[3.5, 35 / 12], **F),
        fn("Follow-up: one-sided dice have no spread", "sum_mean_variance", 5, 1, expected=[5.0, 0.0], **F),
        fn("Follow-up: 10 or more with two d6", "prob_sum_at_least", 2, 6, 10, expected=1 / 6, **F),
        fn("Follow-up: 11 or more with three d6", "prob_sum_at_least", 3, 6, 11, expected=0.5, **F),
        fn("Follow-up: 14 or more with three d6", "prob_sum_at_least", 3, 6, 14, expected=35 / 216, **F),
        fn("Follow-up: t at the smallest total", "prob_sum_at_least", 2, 6, 2, expected=1.0, **F),
        fn("Follow-up: t above the largest total", "prob_sum_at_least", 2, 6, 13, expected=0.0, **F),
    ]
    for i in range(3):
        t.append(fn(f"Random dice #{i + 1}", "sum_distribution", rng.randint(2, 12), rng.randint(2, 12), hidden=True, **T))
    t.append(fn("Many large dice", "sum_distribution", 25, 20, hidden=True, **T))
    t.append(fn("Random mean and variance", "sum_mean_variance", rng.randint(2, 25), rng.randint(2, 20), hidden=True, **F))
    for i in range(3):
        n, s = rng.randint(2, 20), rng.randint(3, 20)
        mean = n * (s + 1) / 2
        sd = (n * (s * s - 1) / 12) ** 0.5
        t.append(fn(f"Random tail #{i + 1}", "prob_sum_at_least", n, s, int(round(mean + rng.uniform(-1.5, 2.5) * sd)), hidden=True, **F))
    return t
