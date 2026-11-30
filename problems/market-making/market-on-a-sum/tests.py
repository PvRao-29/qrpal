import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-6}
F1 = {"tag": "Follow-up 1", "rtol": 1e-9, "atol": 1e-6}
F2 = {"tag": "Follow-up 2", "rtol": 1e-9, "atol": 1e-6}

FULL_DECK = [v for v in range(1, 14) for _ in range(4)]          # ace = 1 ... king = 13, four of each


def tests():
    rng = random.Random(63)
    t = [
        fn("One die", "sum_stats", 1, 6, expected=[3.5, math.sqrt(35 / 12)], **T),
        fn("A one-sided die is a sure thing", "sum_stats", 7, 1, expected=[7.0, 0.0], **T),
        fn("One-sd market on two dice", "quote", 2, 6, 1, expected=[7 - math.sqrt(35 / 6), 7 + math.sqrt(35 / 6)], **T),
        fn("Two-sd market on 100 coins scored 1 or 2", "quote", 100, 2, 2, expected=[140.0, 160.0], **T),
        fn("Random dice #1", "sum_stats", rng.randint(2, 500), rng.randint(2, 100), hidden=True, **T),
        fn("Random dice #2", "sum_stats", rng.randint(2, 500), rng.randint(2, 100), hidden=True, **T),
        fn("Random market #1", "quote", rng.randint(2, 500), rng.randint(2, 100), round(rng.uniform(0.3, 3), 2), hidden=True, **T),
        fn("Random market #2", "quote", rng.randint(2, 500), rng.randint(2, 100), round(rng.uniform(0.3, 3), 2), hidden=True, **T),

        fn("A fixed count is just two dice", "random_sum_stats", 2, 0, 3.5, 35 / 12, expected=[7.0, 35 / 6], **F1),
        fn("A Poisson number of dice", "random_sum_stats", 4, 4, 3.5, 35 / 12, expected=[14.0, 182 / 3], **F1),
        fn("A die decides how many dice", "random_sum_stats", 3.5, 35 / 12, 3.5, 35 / 12, expected=[12.25, 45.9375], **F1),
        fn("Constant terms: only the count is random", "random_sum_stats", 10, 9, 2, 0, expected=[20.0, 36.0], **F1),
        fn("Random count #1", "random_sum_stats", round(rng.uniform(1, 30), 2), round(rng.uniform(0, 40), 2),
           round(rng.uniform(-5, 20), 2), round(rng.uniform(0, 30), 2), hidden=True, **F1),
        fn("Random count #2", "random_sum_stats", round(rng.uniform(1, 30), 2), round(rng.uniform(0, 40), 2),
           round(rng.uniform(-5, 20), 2), round(rng.uniform(0, 30), 2), hidden=True, **F1),

        fn("Deal two of four cards", "fair_value", [1, 2, 3, 4], [], 2, expected=[5.0, math.sqrt(5 / 3)], **F2),
        fn("One card showing, one to come", "fair_value", [1, 2, 3, 4], [4], 1, expected=[6.0, math.sqrt(2 / 3)], **F2),
        fn("Every unseen card gets dealt", "fair_value", [2, 4, 8, 16], [2], 3, expected=[30.0, 0.0], **F2),
        fn("Nothing more to come", "fair_value", [1, 2, 3], [3], 0, expected=[3.0, 0.0], **F2),
        fn("Full deck, king and queen showing, two to come", "fair_value", FULL_DECK, [13, 12], 2,
           expected=[38.56, 5.1030075165813455], **F2),
    ]
    for i in range(2):
        deck = [rng.randint(1, 13) for _ in range(rng.randint(12, 40))]
        known = rng.sample(deck, rng.randint(1, 5))
        t.append(fn(f"Random deck #{i + 1}", "fair_value", deck, known, rng.randint(2, len(deck) - len(known) - 1), hidden=True, **F2))
    return t
