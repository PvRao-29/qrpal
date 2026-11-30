import random
from engine.spec import fn

REL = {"rtol": 1e-9, "atol": 0.0}          # relative only: a tiny tail probability must still be right
ABS = {"rtol": 1e-12, "atol": 1e-9}        # quantiles: nine decimals
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(113)
    t = [
        fn("CDF at zero", "normal_cdf", 0.0, expected=0.5, **REL),
        fn("CDF one sigma below", "normal_cdf", -1.0, expected=0.15865525393145707, **REL),
        fn("CDF ten sigma below", "normal_cdf", -10.0, expected=7.619853024160525e-24, **REL),
        fn("Median", "normal_quantile", 0.5, expected=0.0, **ABS),
        fn("97.5%", "normal_quantile", 0.975, expected=1.959963984540054, **ABS),
        fn("2.5%", "normal_quantile", 0.025, expected=-1.959963984540054, **ABS),
        fn("Lower tail, 1e-12", "normal_quantile", 1e-12, expected=-7.0344838253011, **ABS),
        fn("Upper tail, twelve nines", "normal_quantile", 0.999999999999, **ABS),
    ]
    t.append(fn("Random x", "normal_cdf", round(rng.uniform(-6, 4), 3), hidden=True, **REL))
    t.append(fn("CDF far above", "normal_cdf", 9.0, expected=1.0, hidden=True, **REL))
    t.append(fn("CDF thirty sigma below", "normal_cdf", -30.0, hidden=True, **REL))
    for i in range(2):
        t.append(fn(f"Random central p #{i + 1}", "normal_quantile", round(rng.uniform(0.02, 0.98), 4), hidden=True, **ABS))
    t.append(fn("Lower tail, 1e-20", "normal_quantile", 1e-20, expected=-9.262340089798408, hidden=True, **ABS))
    t.append(fn("Upper tail, nine nines", "normal_quantile", 0.999999999, hidden=True, **ABS))
    t.append(fn("Upper tail, 1 - 2^-40", "normal_quantile", 1 - 2.0 ** -40, hidden=True, **ABS))
    t.append(fn("Just above the median", "normal_quantile", 0.5000001, hidden=True, **ABS))

    t += [
        fn("Follow-up: 95% interval", "two_sided_z", 0.95, expected=1.959963984540054, **ABS, **F),
        fn("Follow-up: the quartiles", "two_sided_z", 0.5, expected=0.6744897501960817, **ABS, **F),
        fn("Follow-up: confidence twelve nines", "two_sided_z", 0.999999999999, **ABS, **F),
        fn("Follow-up: within two sigma", "prob_within", 2.0, expected=0.9544997361036416, **REL, **F),
        fn("Follow-up: within nothing", "prob_within", 0.0, expected=0.0, **REL, **F),
        fn("Follow-up: a sliver around zero", "prob_within", 1e-8, expected=7.978845608028654e-09, **REL, **F),
    ]
    for i in range(2):
        t.append(fn(f"Follow-up: random confidence #{i + 1}", "two_sided_z", round(rng.uniform(0.05, 0.995), 4),
                    hidden=True, **ABS, **F))
    t.append(fn("Follow-up: confidence nine nines", "two_sided_z", 0.999999999, hidden=True, **ABS, **F))
    for i in range(2):
        t.append(fn(f"Follow-up: random k #{i + 1}", "prob_within", round(rng.uniform(0.05, 4.5), 3), hidden=True, **REL, **F))
    t.append(fn("Follow-up: a tiny k", "prob_within", 3e-11, hidden=True, **REL, **F))
    return t
