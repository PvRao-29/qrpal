import random
from engine.spec import fn

T = {"rtol": 1e-9}


def tests():
    rng = random.Random(707)
    t = [
        fn("Ten observations", "min_significant_corr", 10, 1.96, expected=0.6296345164631946, **T),     # 0.6296345
        fn("185 observations", "min_significant_corr", 185, 1.96, expected=0.1442712141307921, **T),    # 0.1442712
        fn("103 observations at z = 2", "min_significant_corr", 103, 2, expected=0.197375320224904, **T),   # tanh(0.2)
        fn("The smallest allowed sample", "min_significant_corr", 4, 1.96, expected=0.9610898308636139, **T),  # tanh(1.96)
        fn("A stricter threshold", "min_significant_corr", 250, 3.66, **T),
    ]
    for i in range(4):
        t.append(fn(f"Random n and z #{i + 1}", "min_significant_corr", rng.randint(5, 5000),
                    round(rng.uniform(1, 4), 3), hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: how much data for r = 0.1", "sample_size_for_corr", 0.1, 1.96, expected=385, **F),
        fn("Follow-up: r = 0.63 just clears the n = 10 bar", "sample_size_for_corr", 0.63, 1.96, expected=10, **F),
        fn("Follow-up: a negative correlation", "sample_size_for_corr", -0.3, 1.96, expected=44, **F),
        fn("Follow-up: almost perfect correlation", "sample_size_for_corr", 0.999, 1.96, expected=4, **F),
        fn("Follow-up: t-statistic, r = 0.6 from 18 points", "corr_t_stat", 0.6, 18, expected=3.0, **F, **T),
        fn("Follow-up: t-statistic, r = -0.8 from 11 points", "corr_t_stat", -0.8, 11, expected=-4.0, **F, **T),
        fn("Follow-up: sample size, r = 0.42 at z = 2.5", "sample_size_for_corr", 0.42, 2.5, hidden=True, **F),
        fn("Follow-up: sample size, r = -0.75 at z = 3", "sample_size_for_corr", -0.75, 3, hidden=True, **F),
        fn("Follow-up: sample size, r = 0.035 at z = 2", "sample_size_for_corr", 0.035, 2, hidden=True, **F),
    ]
    for i in range(2):
        t.append(fn(f"Follow-up: random t-statistic #{i + 1}", "corr_t_stat", round(rng.uniform(-0.95, 0.95), 3),
                    rng.randint(3, 400), hidden=True, **F, **T))
    return t
