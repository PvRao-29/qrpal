import math
import random
from fractions import Fraction
from engine.spec import fn

P = {"rtol": 1e-9, "atol": 0.0}        # probabilities can be tiny: relative tolerance only
D = {"rtol": 1e-9}                     # differences: default absolute floor of 1e-12


def _binom(n, k, p):
    """Exact rational binomial probability for a decimal p (independent of solution.py)."""
    q = Fraction(str(p))
    return float(math.comb(n, k) * q ** k * (1 - q) ** (n - k)) if 0 <= k <= n else 0.0


def _geom(p, k):
    q = Fraction(str(p))
    return float((1 - q) ** (k - 1) * q)


def tests():
    rng = random.Random(2302)
    t = [
        fn("Binomial: 3 heads in 10", "binomial_pmf", 10, 3, 0.5, expected=120 / 1024, **P),
        fn("Binomial: 7 of 20 at p = 0.3", "binomial_pmf", 20, 7, 0.3, expected=_binom(20, 7, 0.3), **P),
        fn("Binomial: every trial succeeds", "binomial_pmf", 5, 5, 1.0, expected=1.0, **P),
        fn("Binomial: more successes than trials", "binomial_pmf", 5, 7, 0.3, expected=0.0, **P),
        fn("Poisson: 2 events when 3 are expected", "poisson_pmf", 3, 2, expected=4.5 * math.exp(-3), **P),
        fn("Geometric: first six on the third roll", "geometric_pmf", 1 / 6, 3, expected=25 / 216, **P),
        fn("Exponential: two units at rate 0.5", "exponential_survival", 0.5, 2, expected=math.exp(-1), **P),
    ]
    n, p = rng.randint(30, 100), round(rng.uniform(0.05, 0.95), 3)
    k = max(0, min(n, round(n * p) + rng.randint(-6, 6)))
    t.append(fn("Random binomial", "binomial_pmf", n, k, p, expected=_binom(n, k, p), hidden=True, **P))
    t.append(fn("Random Poisson", "poisson_pmf", round(rng.uniform(0.5, 30), 3), rng.randint(0, 40), hidden=True, **P))
    p, k = round(rng.uniform(0.02, 0.6), 3), rng.randint(2, 25)
    t.append(fn("Random geometric", "geometric_pmf", p, k, expected=_geom(p, k), hidden=True, **P))
    t.append(fn("Random exponential", "exponential_survival", round(rng.uniform(0.1, 5), 3), round(rng.uniform(0.1, 6), 3),
                hidden=True, **P))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: a good approximation (n = 100, p = 0.02)", "poisson_approx_error", 100, 0.02, 2,
           expected=_binom(100, 2, 0.02) - 2 * math.exp(-2), **F, **D),
        fn("Follow-up: a poor one (n = 10, p = 0.5)", "poisson_approx_error", 10, 0.5, 5,
           expected=252 / 1024 - 5 ** 5 / 120 * math.exp(-5), **F, **D),
        fn("Follow-up: beyond n the binomial is zero", "poisson_approx_error", 3, 0.5, 4,
           expected=-(1.5 ** 4) / 24 * math.exp(-1.5), **F, **D),
        fn("Follow-up: survived 10, two more", "exp_conditional_survival", 0.5, 10, 2, expected=math.exp(-1), **F, **P),
        fn("Follow-up: a very old component", "exp_conditional_survival", 2.0, 1000, 0.5, expected=math.exp(-1), **F, **P),
    ]
    for i in range(2):
        n, p = rng.randint(20, 100), round(rng.uniform(0.01, 0.2), 3)
        t.append(fn(f"Follow-up: random approximation #{i + 1}", "poisson_approx_error", n, p,
                    max(0, round(n * p) + rng.randint(-1, 3)), hidden=True, **F, **D))
    for i in range(2):
        t.append(fn(f"Follow-up: random age #{i + 1}", "exp_conditional_survival", round(rng.uniform(0.2, 3), 3),
                    round(rng.uniform(1, 2000), 2), round(rng.uniform(0.1, 3), 3), hidden=True, **F, **P))
    return t
