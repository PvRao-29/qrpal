"""Independent oracle for the Monte Carlo sample sizes: no closed form for n. Each answer is found by searching
for the smallest n >= 1 that satisfies the defining inequality, decided exactly in rational arithmetic
(fractions.Fraction; every float input is an exact binary fraction): z^2 V <= eps^2 n, with V the per-path
variance built from its definition (Var(1{hit}) = E[1{hit}] - E[1{hit}]^2, and Var(A - B) from the covariance
matrix). Doubling, then bisection. check() tests monotonicity and symmetry properties on the reference."""
from fractions import Fraction


def _smallest(ok):
    if ok(1):
        return 1
    hi = 2
    while not ok(hi):
        hi *= 2
    lo = hi // 2                      # ok(lo) is false, ok(hi) is true
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return hi


def _for_variance(v, target, z):
    Z, T = Fraction(z), Fraction(target)
    return _smallest(lambda n: Z * Z * v <= T * T * n)


def sims_needed(p, eps, z):
    P = Fraction(p)
    return _for_variance(P - P * P, eps, z)


def sims_needed_relative(p, rel, z):
    P = Fraction(p)
    if P == 0:
        return None
    return _for_variance(P - P * P, Fraction(rel) * P, z)


def sims_needed_difference(sd1, sd2, rho, eps, z):
    a, b, r = Fraction(sd1), Fraction(sd2), Fraction(rho)
    cov = [[a * a, r * a * b], [r * a * b, b * b]]
    w = (1, -1)
    v_crn = sum(w[i] * w[j] * cov[i][j] for i in range(2) for j in range(2))
    v_ind = a * a + b * b
    return [_for_variance(v_ind, eps, z), _for_variance(v_crn, eps, z)]


def check(ref):
    import random
    rng = random.Random(11)
    fails = []
    for _ in range(300):
        p, eps, z = rng.uniform(0.001, 0.999), rng.uniform(0.001, 0.1), rng.uniform(1, 3)
        a, b = ref["sims_needed"](p, eps, z), ref["sims_needed"](p, eps / 2, z)
        if not (3.9 * a - 4 <= b <= 4 * a + 1):
            fails.append(f"halving eps should multiply n by about 4: {a} -> {b} (p={p}, eps={eps}, z={z})")
        if abs(ref["sims_needed"](1 - p, eps, z) - a) > 1:
            fails.append(f"sims_needed is not symmetric in p and 1 - p (p={p})")
        s1, s2, rho = rng.uniform(0, 2), rng.uniform(0, 2), rng.uniform(0, 1)
        ind, crn = ref["sims_needed_difference"](s1, s2, rho, eps, z)
        if crn > ind:
            fails.append(f"common random numbers with rho = {rho} >= 0 needed more paths ({crn} > {ind})")
    return fails
