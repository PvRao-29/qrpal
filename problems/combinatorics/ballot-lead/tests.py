import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-12}


def tests():
    rng = random.Random(1501)
    t = [
        fn("Three to one, factor 2", "count_k_ahead", 3, 1, 2, expected=1),
        fn("Three to one, factor 1", "count_k_ahead", 3, 1, 1, expected=2),
        fn("Unopposed", "count_k_ahead", 6, 0, 3, expected=1),
        fn("Exactly on the line at the end", "count_k_ahead", 4, 2, 2, expected=0),
        fn("Five to two, factor 2 (hand count)", "count_k_ahead", 5, 2, 2, expected=3),   # C(7,2) = 21 orders, enumerated
        fn("Probability, three to one, factor 2", "prob_k_ahead", 3, 1, 2, expected=0.25, **T),
        fn("Probability, five to two, factor 2", "prob_k_ahead", 5, 2, 2, expected=1 / 7, **T),
        fn("Probability, impossible", "prob_k_ahead", 4, 2, 2, expected=0.0, **T),
        fn("Probability, factor 3", "prob_k_ahead", 10, 3, 3, **T),
    ]
    for i in range(3):
        k = rng.randint(1, 6)
        b = rng.randint(5, 150)
        a = k * b + rng.randint(1, 400)
        t.append(fn(f"Random count #{i + 1}", "count_k_ahead", a, b, k, hidden=True))
    t.append(fn("A large count, factor 4", "count_k_ahead", 2400, 590, 4, hidden=True))
    for i in range(2):
        k = rng.randint(1, 10)
        b = rng.randint(10, 3000)
        a = k * b + rng.randint(1, 3000)
        t.append(fn(f"Random probability #{i + 1}", "prob_k_ahead", a, b, k, hidden=True, **T))
    t.append(fn("A trillion ballots", "prob_k_ahead", 10 ** 12, 2 * 10 ** 11 - 7, 5, hidden=True, **T))
    t += [
        fn("Follow-up: one each", "expected_ties", 1, 1, expected=1.0, **F),
        fn("Follow-up: two each", "expected_ties", 2, 2, expected=10 / 6, **F),
        fn("Follow-up: unopposed", "expected_ties", 3, 0, expected=0.0, **F),
        fn("Follow-up: three to two", "expected_ties", 3, 2, **F),
        fn("Follow-up: random #1", "expected_ties", rng.randint(20, 400), rng.randint(20, 400), hidden=True, **F),
        fn("Follow-up: a close race of 10,000", "expected_ties", 5000, 4990, hidden=True, **F),
        fn("Follow-up: a landslide", "expected_ties", 8000, 2000, hidden=True, **F),
        fn("Follow-up: a million ballots", "expected_ties", 500000, 500000, hidden=True, **F),
    ]
    return t
