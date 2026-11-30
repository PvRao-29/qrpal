import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-9}


def _params(rng, n_lo, n_hi, c_lo, c_hi):
    """Random (X, N, eta, sigma, lam) with lam * sigma^2 / eta roughly between c_lo and c_hi."""
    X = rng.randint(1, 500) * 1000
    N = rng.randint(n_lo, n_hi)
    eta = round(rng.uniform(0.01, 0.5), 3)
    sigma = round(rng.uniform(0.2, 3.0), 2)
    lam = round(rng.uniform(c_lo, c_hi) * eta / sigma ** 2, 5)
    return X, N, eta, sigma, lam


def tests():
    rng = random.Random(909)
    t = [
        fn("No risk aversion: equal slices", "optimal_schedule", 100, 4, 0.1, 2.0, 0, expected=[100.0, 75.0, 50.0, 25.0, 0.0], **T),
        fn("One period: nothing to choose", "optimal_schedule", 500, 1, 0.1, 1.0, 0.3, expected=[500.0, 0.0], **T),
        fn("Two periods, by hand", "optimal_schedule", 1000, 2, 0.1, 1.0, 0.05, expected=[1000.0, 400.0, 0.0], **T),
        fn("Three periods", "optimal_schedule", 2100, 3, 0.1, 1.0, 0.05, expected=[2100.0, 1000.0, 400.0, 0.0], **T),
        fn("Urgent: two thirds goes in the first period", "optimal_schedule", 9100, 3, 0.3, 1.0, 0.4, expected=[9100.0, 3000.0, 900.0, 0.0], **T),
        fn("A ten-period sale", "optimal_schedule", 100000, 10, 2e-05, 0.3, 1e-05, **T),
        fn("A panic sale: nearly everything at once, and no overflow", "optimal_schedule", 1000, 60, 0.001, 10.0, 2.0, **T),
    ]
    for i in range(3):
        t.append(fn(f"Random short schedule #{i + 1}", "optimal_schedule", *_params(rng, 2, 8, 0.05, 3.0), hidden=True, **T))
    t.append(fn("Random medium schedule", "optimal_schedule", *_params(rng, 20, 60, 0.01, 0.5), hidden=True, **T))
    t.append(fn("Long and urgent: mind the overflow", "optimal_schedule", 1000000, 1500, 0.01, 0.3, 0.05, hidden=True, **T))
    t.append(fn("Long and nearly risk-neutral", "optimal_schedule", 250000, 400, 0.05, 0.02, 1e-06, hidden=True, **T))
    t += [
        fn("Cost of the two-period optimum", "schedule_cost", 1000, 2, 0.1, 1.0, 0.05, expected=[52000.0, 160000.0], **F),
        fn("Cost of two equal slices", "twap_cost", 1000, 2, 0.1, 1.0, expected=[50000.0, 250000.0], **F),
        fn("With no risk aversion the optimum is the equal-slice schedule", "schedule_cost", 100, 4, 0.1, 2.0, 0, expected=[250.0, 35000.0], **F),
    ]
    t.append(fn("Random cost #1", "schedule_cost", *_params(rng, 2, 8, 0.05, 3.0), hidden=True, **F))
    t.append(fn("Random cost #2", "schedule_cost", *_params(rng, 20, 60, 0.01, 0.5), hidden=True, **F))
    t.append(fn("Random equal slices", "twap_cost", *_params(rng, 3, 60, 0.01, 0.5)[:4], hidden=True, **F))
    t.append(fn("Cost of a long, urgent schedule", "schedule_cost", 1000000, 1500, 0.01, 0.3, 0.05, hidden=True, **F))
    return t
