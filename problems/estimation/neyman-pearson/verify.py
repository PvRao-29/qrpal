"""Independent oracle for the Neyman-Pearson problem.

np_power: the linear-programming dual instead of the greedy. The power of the best test is
    min over lambda >= 0 of  lambda alpha + sum_x max(p1(x) - lambda p0(x), 0),
a convex piecewise-linear function whose minimum sits at lambda = 0 or at one of the ratios p1 / p0; every
candidate is evaluated in exact rational arithmetic (alpha = 0 is the limit lambda -> infinity: the p1-mass where
p0 = 0). No sorting, no greedy, no tie handling.

binomial_mp_test: exact integer arithmetic. With p = a / 2^m (a float is an exact binary fraction) every pmf value
is C(n, k) a^k (2^m - a)^(n - k) / 2^(mn), so tails are exact integers over a common denominator; c is found by
scanning, gamma and the power are exact fractions, rounded once. check() tests that the binomial test's size is
alpha and that no other test of size alpha is more powerful than the one np_power reports."""
import math
from fractions import Fraction


def np_power(p0, p1, alpha):
    P0, P1, A = [Fraction(x) for x in p0], [Fraction(x) for x in p1], Fraction(alpha)
    free = sum(b for a, b in zip(P0, P1) if a == 0)
    if A == 0:
        return float(min(free, Fraction(1)))
    cands = {Fraction(0)} | {b / a for a, b in zip(P0, P1) if a > 0}
    best = min(lam * A + sum(max(b - lam * a, Fraction(0)) for a, b in zip(P0, P1)) for lam in cands)
    return float(min(best, Fraction(1)))


def _pmf_numerators(n, p):
    f = Fraction(p)
    a, den = f.numerator, f.denominator          # den is a power of two
    b = den - a
    return [math.comb(n, k) * a ** k * b ** (n - k) for k in range(n + 1)], den ** n


def binomial_mp_test(n, p0, p1, alpha):
    num0, d0 = _pmf_numerators(n, p0)
    num1, d1 = _pmf_numerators(n, p1)
    A = Fraction(alpha)
    tail = 0                                  # numerator of P0(X > c)
    c = n
    while c > 0 and Fraction(tail + num0[c], d0) <= A:
        tail += num0[c]
        c -= 1
    gamma = (A - Fraction(tail, d0)) / Fraction(num0[c], d0)
    power = Fraction(sum(num1[c + 1:]), d1) + gamma * Fraction(num1[c], d1)
    return [c, float(gamma), float(power)]


def check(ref):
    import random
    rng = random.Random(2)
    fails = []
    for trial in range(200):
        m = rng.randint(2, 7)
        w0 = [rng.random() for _ in range(m)]
        w1 = [rng.random() for _ in range(m)]
        p0 = [x / sum(w0) for x in w0]
        p1 = [x / sum(w1) for x in w1]
        alpha = rng.uniform(0.01, 0.6)
        best = ref["np_power"](p0, p1, alpha)
        # a random randomised test of size at most alpha can never beat it
        phi = [rng.random() for _ in range(m)]
        size = sum(f * a for f, a in zip(phi, p0))
        scale = min(1.0, alpha / size)
        if sum(f * scale * b for f, b in zip(phi, p1)) > best + 1e-12:
            fails.append(f"a random size-{alpha} test beats np_power (trial {trial})")
    for n, a0, a1, alpha in ((20, 0.5, 0.7, 0.05), (200, 0.1, 0.15, 0.01), (7, 0.3, 0.9, 0.2)):
        c, g, _ = ref["binomial_mp_test"](n, a0, a1, alpha)
        pm = [math.comb(n, k) * a0 ** k * (1 - a0) ** (n - k) for k in range(n + 1)]
        size = sum(pm[c + 1:]) + g * pm[c]
        if not math.isclose(size, alpha, rel_tol=1e-9):
            fails.append(f"binomial_mp_test{(n, a0, a1, alpha)} has size {size}, not alpha")
    return fails
