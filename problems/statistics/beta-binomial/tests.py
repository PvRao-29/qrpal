import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(808)
    t = [
        fn("Uniform prior, three heads in three", "posterior_mean", 1, 1, 3, 3, expected=0.8, **T),     # rule of succession
        fn("Beta(2, 2) prior, seven heads in ten", "posterior_mean", 2, 2, 7, 10, expected=9 / 14, **T),
        fn("Half-integer prior, no heads in four", "posterior_mean", 0.5, 0.5, 0, 4, expected=0.1, **T),
        fn("A strong prior barely moves", "posterior_mean", 10, 10, 3, 3, expected=13 / 23, **T),
        fn("No data returns the prior mean", "posterior_mean", 3, 1, 0, 0, expected=0.75, **T),
    ]
    for i in range(4):
        n = rng.randint(1, 200)
        t.append(fn(f"Random prior and data #{i + 1}", "posterior_mean", round(rng.uniform(0.2, 8), 2),
                    round(rng.uniform(0.2, 8), 2), rng.randint(0, n), n, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: uniform prior, no data, four heads", "prob_next_all_heads", 1, 1, 0, 0, 4, expected=0.2, **F, **T),
        fn("Follow-up: two more heads after three", "prob_next_all_heads", 1, 1, 3, 3, 2, expected=2 / 3, **F, **T),
        fn("Follow-up: Beta(2, 3) prior, 4 of 6, three more", "prob_next_all_heads", 2, 3, 4, 6, 3, expected=28 / 143, **F, **T),
        fn("Follow-up: zero further flips", "prob_next_all_heads", 5, 2, 1, 4, 0, expected=1.0, **F, **T),
        fn("Follow-up: mass above 0.3, uniform prior, no data", "credible_mass_above", 1, 1, 0, 0, 0.3, expected=0.7, **F, **T),
        fn("Follow-up: mass above 0.5 after three heads", "credible_mass_above", 1, 1, 3, 3, 0.5, expected=0.9375, **F, **T),
        fn("Follow-up: mass above 0.5, Beta(2, 2), 7 of 10", "credible_mass_above", 2, 2, 7, 10, 0.5, expected=7099 / 8192, **F, **T),
    ]
    for i in range(2):
        n = rng.randint(0, 60)
        t.append(fn(f"Follow-up: random predictive #{i + 1}", "prob_next_all_heads", round(rng.uniform(0.3, 6), 2),
                    round(rng.uniform(0.3, 6), 2), rng.randint(n // 2, n), n, rng.randint(2, 12), hidden=True, **F, **T))
    for i in range(2):
        n = rng.randint(5, 60)
        k = rng.randint(n // 4, 3 * n // 4)
        x = round(min(0.95, max(0.05, k / n + rng.uniform(-0.12, 0.12))), 3)
        t.append(fn(f"Follow-up: random credible mass #{i + 1}", "credible_mass_above", rng.randint(1, 5),
                    rng.randint(1, 5), k, n, x, hidden=True, **F, **T))
    # A strong prior: N = A + B - 1 is in the thousands, so C(N, j) alone overflows a double.
    t.append(fn("Follow-up: strong symmetric prior", "credible_mass_above", 2000, 2000, 10, 20, 0.5,
                expected=0.5, hidden=True, **F, **T))           # Beta(2010, 2010) is symmetric about 1/2
    t.append(fn("Follow-up: strong lopsided prior", "credible_mass_above", 3000, 1000, 40, 100, 0.74,
                expected=0.5868639249835031, hidden=True, **F, **T))    # exact integer arithmetic, verify.py
    return t
