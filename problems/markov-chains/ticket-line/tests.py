import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(22)
    t = [
        fn("One of each", "prob_no_stall", 1, 1, expected=0.5, **T),
        fn("Two of each", "prob_no_stall", 2, 2, expected=1 / 3, **T),
        fn("Three fives, two tens", "prob_no_stall", 3, 2, expected=0.5, **T),
        fn("Nobody needs change", "prob_no_stall", 5, 0, expected=1.0, **T),
        fn("More tens than fives", "prob_no_stall", 2, 3, expected=0.0, **T),
        fn("Empty queue", "prob_no_stall", 0, 0, expected=1.0, **T),
        fn("Follow-up: 2 votes to 1", "prob_always_ahead", 2, 1, expected=1 / 3, **F),
        fn("Follow-up: 3 votes to 2", "prob_always_ahead", 3, 2, expected=0.2, **F),
        fn("Follow-up: 5 votes to 3", "prob_always_ahead", 5, 3, expected=0.25, **F),
        fn("Follow-up: unopposed", "prob_always_ahead", 4, 0, expected=1.0, **F),
        fn("Follow-up: a one-vote win out of 1999", "prob_always_ahead", 1000, 999, expected=1 / 1999, **F),
    ]
    for k in range(2):
        n = rng.randint(5, 60)
        t.append(fn(f"Random queue #{k + 1}", "prob_no_stall", n, rng.randint(1, n), hidden=True, **T))
    t.append(fn("Equal numbers, long queue", "prob_no_stall", 400, 400, expected=1 / 401, hidden=True, **T))
    for k in range(3):
        a = rng.randint(3, 80)
        t.append(fn(f"Random count #{k + 1}", "prob_always_ahead", a, rng.randint(1, a - 1), hidden=True, **F))
    # sizes that only a closed form survives; kept last so that a slow solution still gets a verdict on the rest
    t.append(fn("A million fives, almost as many tens", "prob_no_stall", 10 ** 6, 10 ** 6 - 10,
                expected=11 / 1000001, hidden=True, **T))
    t.append(fn("A billion tens, one five short", "prob_no_stall", 10 ** 9 - 1, 10 ** 9, expected=0.0, hidden=True, **T))
    t.append(fn("A landslide of a billion votes", "prob_always_ahead", 10 ** 9, 10 ** 8, expected=9 / 11, hidden=True, **F))
    return t
