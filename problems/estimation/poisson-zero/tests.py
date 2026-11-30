import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-300}


def _poisson(rng, lam):
    # inversion by sequential search, in log space so that large means do not underflow e^-lam
    if lam > 500:
        return max(0, round(rng.gauss(lam, math.sqrt(lam))))
    u, k, logp = rng.random(), 0, -lam
    c = math.exp(logp)
    while c < u:
        k += 1
        logp += math.log(lam / k)
        c += math.exp(logp)
    return k


def tests():
    rng = random.Random(4507)
    t = [
        fn("No events at all", "rb_zero", [0, 0, 0], expected=1.0, **T),
        fn("One event in two observations", "rb_zero", [1, 0], expected=0.5, **T),
        fn("Four observations", "rb_zero", [2, 1, 0, 3], expected=(3 / 4) ** 6, **T),
        fn("A single observation that is zero", "rb_zero", [0], expected=1.0, **T),
        fn("A single observation that is not", "rb_zero", [3], expected=0.0, **T),
        fn("Empty", "rb_zero", [], expected=None),
        fn("A rate of about 450 per observation", "rb_zero", [_poisson(rng, 450) for _ in range(1000)], **T),
        fn("Variances at lambda = 1, n = 1", "zero_estimator_variances", 1.0, 1,
           expected=[math.exp(-1) * (1 - math.exp(-1)), math.exp(-1) * (1 - math.exp(-1)), math.exp(-2)], **T),
        fn("Variances at lambda = 2, n = 10", "zero_estimator_variances", 2.0, 10, **T),
        # 1 - e^-lambda and e^(lambda/n) - 1 both cancel completely without expm1
        fn("A tiny rate", "zero_estimator_variances", 1e-10, 5, **T),
        fn("A billion observations", "zero_estimator_variances", 1e-6, 10 ** 9, **T),
        fn("A large rate", "zero_estimator_variances", 300.0, 1, **T),
    ]
    for i in range(3):
        n = rng.choice([5, 30, 400])
        lam = round(10 ** rng.uniform(-2, 1), 4)
        t.append(fn(f"Random sample, hidden #{i + 1}", "rb_zero", [_poisson(rng, lam) for _ in range(n)], hidden=True, **T))
        t.append(fn(f"Variances, hidden #{i + 1}", "zero_estimator_variances", lam, n, hidden=True, **T))
    t.append(fn("Variances, huge n, hidden", "zero_estimator_variances", 0.003, 10 ** 12, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: k = 0 is the zero estimator", "rb_pk", [2, 1, 0, 3], 0, expected=(3 / 4) ** 6, **F, **T),
        fn("Follow-up: P(X = 1) from four observations", "rb_pk", [2, 1, 0, 3], 1, expected=6 * (1 / 4) * (3 / 4) ** 5, **F, **T),
        fn("Follow-up: more than the total", "rb_pk", [1, 0, 2], 4, expected=0.0, **F, **T),
        fn("Follow-up: a single observation", "rb_pk", [5], 5, expected=1.0, **F, **T),
        fn("Follow-up: empty", "rb_pk", [], 2, expected=None, **F),
        # T = 1e6: C(T, k) has tens of thousands of digits and (1/n)^k underflows; work with logarithms
        fn("Follow-up: a million events", "rb_pk", [20000] * 50, 20000, **F, **T),
        fn("Follow-up: far in the tail", "rb_pk", [20000] * 50, 18000, **F, **T),
    ]
    for i in range(3):
        n = rng.choice([4, 50, 300])
        lam = round(10 ** rng.uniform(-0.5, 1.5), 3)
        xs = [_poisson(rng, lam) for _ in range(n)]
        k = max(0, round(lam + rng.uniform(-2, 2) * math.sqrt(lam)))
        t.append(fn(f"Follow-up: random sample, hidden #{i + 1}", "rb_pk", xs, k, hidden=True, **F, **T))
    t.append(fn("Follow-up: half a million events, hidden", "rb_pk", [_poisson(rng, 5000) for _ in range(100)], 5100,
                hidden=True, **F, **T))
    return t
