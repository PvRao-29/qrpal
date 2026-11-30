import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(102)
    t = [
        fn("Powers of two", "geometric_sum", 1, 2, 10, expected=1023.0, **T),
        fn("Ratio one", "geometric_sum", 3, 1, 7, expected=21.0, **T),
        fn("No terms", "geometric_sum", 5, 0.5, 0, expected=0.0, **T),
        fn("One term", "geometric_sum", 5, 0.5, 1, expected=5.0, **T),
        fn("Alternating signs", "geometric_sum", 1, -1, 5, expected=1.0, **T),
        fn("Halves", "geometric_sum", 1, 0.5, 4, expected=1.875, **T),
        fn("Infinite halves", "geometric_total", 1, 0.5, expected=2.0, **T),
        fn("Negative ratio", "geometric_total", 3, -0.5, expected=2.0, **T),
        fn("Ratio one diverges", "geometric_total", 1, 1, expected=None),
        fn("Ratio minus one does not settle", "geometric_total", 1, -1, expected=None),
        fn("Weighted halves", "weighted_geometric", 0.5, expected=2.0, **T),
        fn("Weighted, ratio 5/6", "weighted_geometric", 5 / 6, expected=30.0, **T),
        fn("Weighted, ratio zero", "weighted_geometric", 0.0, expected=0.0, **T),
        fn("Weighted diverges", "weighted_geometric", 1.25, expected=None),
    ]
    for i in range(3):
        a = round(rng.uniform(-5, 5), 2) or 1.0
        r = round(rng.choice([rng.uniform(-0.95, 0.95), rng.uniform(1.05, 2.5), rng.uniform(-2.5, -1.05)]), 3)
        t.append(fn(f"Random finite sum #{i + 1}", "geometric_sum", a, r, rng.randint(2, 40), hidden=True, **T))
    t.append(fn("Random finite sum, ratio exactly 1", "geometric_sum", 2.75, 1.0, 37, hidden=True, **T))
    for i in range(2):
        t.append(fn(f"Random infinite sum #{i + 1}", "geometric_total", round(rng.uniform(0.5, 9), 2),
                    round(rng.uniform(-0.97, 0.97), 3), hidden=True, **T))
    for i in range(2):
        t.append(fn(f"Random weighted sum #{i + 1}", "weighted_geometric", round(rng.uniform(-0.95, 0.95), 3),
                    hidden=True, **T))

    t += [
        fn("Follow-up: ten payments at 5%", "annuity_pv", 100, 0.05, 10, expected=772.1734929184818, **T, **F),
        fn("Follow-up: zero rate", "annuity_pv", 100, 0, 10, expected=1000.0, **T, **F),
        fn("Follow-up: one payment", "annuity_pv", 105, 0.05, 1, expected=100.0, **T, **F),
        fn("Follow-up: no payments", "annuity_pv", 50, 0.03, 0, expected=0.0, **T, **F),
        fn("Follow-up: perpetuity at 4%", "perpetuity_pv", 5, 0.04, expected=125.0, **T, **F),
        fn("Follow-up: perpetuity at zero rate", "perpetuity_pv", 5, 0, expected=None, **F),
        fn("Follow-up: perpetuity at a negative rate", "perpetuity_pv", 5, -0.01, expected=None, **F),
    ]
    for i in range(3):
        t.append(fn(f"Follow-up: random annuity #{i + 1}", "annuity_pv", round(rng.uniform(1, 500), 2),
                    round(rng.uniform(0.001, 0.2), 4), rng.randint(2, 360), hidden=True, **T, **F))
    t.append(fn("Follow-up: random perpetuity", "perpetuity_pv", round(rng.uniform(1, 500), 2),
                round(rng.uniform(0.005, 0.2), 4), hidden=True, **T, **F))
    return t
