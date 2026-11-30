import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-14}
PHI0 = 1 / math.sqrt(2 * math.pi)


def _Phi(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


def _poisson_upper(lam, a):
    """P(Poisson(lam) >= a) = P(Gamma(a) <= lam) for integer a: 1 - sum_{k < a} e^-lam lam^k / k!."""
    term, tot = math.exp(-lam), 0.0
    for k in range(a):
        tot += term
        term *= lam / (k + 1)
    return 1 - tot


def tests():
    rng = random.Random(4609)
    t = [
        fn("No correction is the normal", "edgeworth_cdf", 1.3, 10, 2.0, 6.0, 0, expected=_Phi(1.3), **T),
        # at x = 0 only the skewness term survives: 1/2 + phi(0) g / (6 sqrt n)
        fn("Worked example", "edgeworth_cdf", 0.0, 10, 2.0, 6.0, 1, expected=0.5 + PHI0 * 2 / (6 * math.sqrt(10)), **T),
        # He_2(1) = 0: the first correction vanishes at x = 1
        fn("The skewness term vanishes at x = 1", "edgeworth_cdf", 1.0, 20, 2.0, 6.0, 1, expected=_Phi(1.0), **T),
        fn("Two terms at x = 1", "edgeworth_cdf", 1.0, 20, 2.0, 6.0, 2, **T),
        fn("Left tail, two terms: below zero", "edgeworth_cdf", -3.0, 20, 2.0, 6.0, 2, **T),
        fn("Symmetric data, fat tails", "edgeworth_cdf", 2.0, 30, 0.0, 9.0, 2, **T),
        fn("Negative skew, deep left tail", "edgeworth_cdf", -5.5, 1000, -0.8, 2.5, 2, **T),
        fn("Quantile, no correction", "cornish_fisher_quantile", 0.975, 10, 2.0, 6.0, 0, expected=1.959963984540054, **T),
        fn("Quantile, one term", "cornish_fisher_quantile", 0.975, 10, 2.0, 6.0, 1, **T),
        fn("Quantile, two terms", "cornish_fisher_quantile", 0.975, 10, 2.0, 6.0, 2, **T),
        # z = 0: only -g/(6 sqrt n) survives (both 1/n polynomials are odd)
        fn("Median of the mean", "cornish_fisher_quantile", 0.5, 10, 2.0, 6.0, 2, expected=-2 / (6 * math.sqrt(10)), **T),
        # z = 1: q = 1 + (-k/12 + g^2/12) / n
        fn("Quantile at z = 1", "cornish_fisher_quantile", _Phi(1.0), 25, 1.0, 3.0, 2,
           expected=1 + (-3.0 / 12 + 1.0 / 12) / 25, **T),
    ]
    for i in range(4):
        args = (round(rng.uniform(-4, 4), 3), rng.choice([5, 20, 60, 250, 10 ** 6]), round(rng.uniform(-2, 2), 3),
                round(rng.uniform(-1, 10), 3), rng.choice([1, 2]))
        t.append(fn(f"Edgeworth, hidden #{i + 1}", "edgeworth_cdf", *args, hidden=True, **T))
    for i in range(4):
        args = (rng.choice([1e-6, 0.001, 0.05, 0.3, 0.9, 0.995, 1 - 1e-6]), rng.choice([5, 20, 60, 250, 10 ** 6]),
                round(rng.uniform(-2, 2), 3), round(rng.uniform(-1, 10), 3), rng.choice([1, 2]))
        t.append(fn(f"Cornish-Fisher, hidden #{i + 1}", "cornish_fisher_quantile", *args, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: ten exponentials at the mean", "gamma_mean_cdf", 0.0, 10, 1.0, expected=_poisson_upper(10.0, 10), **F, **T),
        fn("Follow-up: one exponential", "gamma_mean_cdf", 0.5, 1, 1.0, expected=-math.expm1(-1.5), **F, **T),
        fn("Follow-up: below the support", "gamma_mean_cdf", -1.5, 1, 1.0, expected=0.0, **F, **T),
        # n a = 20, y = 20 - 1.5 sqrt(20)
        fn("Follow-up: twenty exponentials, left tail", "gamma_mean_cdf", -1.5, 20, 1.0,
           expected=_poisson_upper(20 - 1.5 * math.sqrt(20), 20), **F, **T),
        fn("Follow-up: three very skewed draws", "gamma_mean_cdf", 1.0, 3, 0.1, **F, **T),
        fn("Follow-up: deep left tail of ten thousand", "gamma_mean_cdf", -6.0, 10000, 1.0, **F, **T),
    ]
    for i in range(3):
        n, shape = rng.choice([(2, 0.5), (12, 1.0), (400, 2.5), (40, 50.0), (1000, 0.3)])
        t.append(fn(f"Follow-up: gamma, hidden #{i + 1}", "gamma_mean_cdf", round(rng.uniform(-3, 4), 3), n, shape,
                    hidden=True, **F, **T))
    t.append(fn("Follow-up: gamma, right tail, hidden", "gamma_mean_cdf", 5.0, 5000, 2.0, hidden=True, **F, **T))
    return t
