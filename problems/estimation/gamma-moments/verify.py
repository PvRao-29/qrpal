"""Independent oracle for the method of moments: exact rational arithmetic (fractions.Fraction; every float input is
an exact binary fraction) on the RAW moments m1 = mean(x) and m2 = mean(x^2), rounded once at the end. The model
equations are also written in raw moments, E[X^2] = k (k + 1) theta^2 for the gamma and
E[X^2] = a (a + 1) / ((a + b)(a + b + 1)) for the beta, and solved from those, so neither the centring nor the
variance formula of solution.py is reused. check() tests scale equivariance (gamma) and the reflection x -> 1 - x
(beta), which swaps alpha and beta."""
from fractions import Fraction


def _raw(xs):
    n = len(xs)
    fx = [Fraction(x) for x in xs]
    return sum(fx) / n, sum(x * x for x in fx) / n


def gamma_moments(xs):
    if len(xs) < 2 or min(xs) == max(xs):
        return None
    m1, m2 = _raw(xs)
    # m2 / m1^2 = (k + 1) / k  =>  k = 1 / (m2 / m1^2 - 1);  theta = m1 / k
    k = 1 / (m2 / (m1 * m1) - 1)
    return [float(k), float(m1 / k)]


def beta_moments(xs):
    if len(xs) < 2 or min(xs) == max(xs):
        return None
    m1, m2 = _raw(xs)
    # m1 = a / s and m2 = m1 (a + 1) / (s + 1)  =>  m2 (s + 1) = m1 (m1 s + 1)  =>  s (m2 - m1^2) = m1 - m2
    if m2 - m1 * m1 <= 0:
        return None
    s = (m1 - m2) / (m2 - m1 * m1)
    if s <= 0:
        return None
    return [float(m1 * s), float((1 - m1) * s)]


def check(ref):
    import math
    import random
    rng = random.Random(11)
    fails = []
    for trial in range(30):
        xs = [rng.gammavariate(rng.uniform(0.3, 20), rng.uniform(0.1, 5)) for _ in range(rng.randint(2, 60))]
        c = 2.0 ** rng.randint(-40, 40)           # a power of two: scaling is then exact in floats
        k1, t1 = ref["gamma_moments"](xs)
        k2, t2 = ref["gamma_moments"]([c * x for x in xs])
        if not (math.isclose(k1, k2, rel_tol=1e-9) and math.isclose(t2, c * t1, rel_tol=1e-9)):
            fails.append(f"gamma: scaling the data by {c} should scale theta and keep k (trial {trial})")
        ys = [rng.betavariate(rng.uniform(0.3, 9), rng.uniform(0.3, 9)) for _ in range(rng.randint(3, 60))]
        a = ref["beta_moments"](ys)
        b = ref["beta_moments"]([1 - y for y in ys])
        if (a is None) != (b is None) or (a and not (math.isclose(a[0], b[1], rel_tol=1e-6) and math.isclose(a[1], b[0], rel_tol=1e-6))):
            fails.append(f"beta: reflecting the data x -> 1 - x should swap alpha and beta (trial {trial})")
    return fails
