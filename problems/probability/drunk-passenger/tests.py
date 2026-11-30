import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(100)
    t = [
        fn("Last of 100", "prob_own_seat", 100, 100, expected=0.5, **T),
        fn("Second of 100", "prob_own_seat", 100, 2, expected=0.99, **T),
        fn("Passenger 1 of 100", "prob_own_seat", 100, 1, expected=0.01, **T),
        fn("Second to last of 100", "prob_own_seat", 100, 99, expected=2 / 3, **T),
        fn("Three seats, passenger 2", "prob_own_seat", 3, 2, expected=2 / 3, **T),
        fn("One seat", "prob_own_seat", 1, 1, expected=1.0, **T),
        fn("Ten seats, passenger 6", "prob_own_seat", 10, 6, expected=5 / 6, **T),
        fn("Follow-up: one seat", "expected_wrong_seats", 1, expected=0.0, tag="Follow-up", **T),
        fn("Follow-up: two seats", "expected_wrong_seats", 2, expected=1.0, tag="Follow-up", **T),
        fn("Follow-up: three seats", "expected_wrong_seats", 3, expected=1.5, tag="Follow-up", **T),
        fn("Follow-up: 100 seats", "expected_wrong_seats", 100, tag="Follow-up", **T),
    ]
    for i in range(2):
        n = rng.randint(5, 60)
        t.append(fn(f"Random n and k #{i + 1}", "prob_own_seat", n, rng.randint(2, n - 1), hidden=True, **T))
    t.append(fn("A dozen from the back of a big plane", "prob_own_seat", 4000, 3989, hidden=True, **T))
    t.append(fn("Near the back", "prob_own_seat", 853, 850, hidden=True, **T))
    t.append(fn("Passenger 1, hidden", "prob_own_seat", 317, 1, hidden=True, **T))
    for i in range(3):
        t.append(fn(f"Follow-up: random n #{i + 1}", "expected_wrong_seats", rng.randint(5, 3000), tag="Follow-up", hidden=True, **T))
    return t
