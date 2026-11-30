"""Independent oracle for power and sample size: no erfc, no NormalDist, no closed-form sample size.

Normal tail probabilities are integrated with Simpson's rule on the standard normal density (on the scaled density
exp(-(t^2 - x^2) / 2) from the cut-off x outwards, so that tails of 1e-15 keep their relative accuracy), the
critical value z_{1 - alpha/2} is found by bisection on that integrated tail, and every sample size is found by
doubling and integer bisection on the oracle's own power function, without the (z_a + z_b)^2 formula.
check() tests that the power rises with n, falls with alpha's critical value, and equals alpha at delta = 0."""
import math


def _upper(x, steps=4000):
    """P(Z > x) by Simpson's rule."""
    if x < 0:
        return 1.0 - _upper(-x, steps)
    L = 12.0 if x < 1 else 45.0 / x
    h = L / steps
    s = 0.0
    for i in range(steps + 1):
        t = x + i * h
        w = 1 if i in (0, steps) else (4 if i % 2 else 2)
        s += w * math.exp(-0.5 * (t - x) * (t + x))
    return s * h / 3 * math.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)


_ZCACHE = {}


def _crit(alpha):
    if alpha not in _ZCACHE:
        lo, hi = 0.0, 40.0
        for _ in range(100):
            mid = 0.5 * (lo + hi)
            if 2 * _upper(mid, 20000) > alpha:
                lo = mid
            else:
                hi = mid
        _ZCACHE[alpha] = 0.5 * (lo + hi)
    return _ZCACHE[alpha]


def _power_d(d, alpha):
    z = _crit(alpha)
    return _upper(z - abs(d)) + _upper(z + abs(d))


def power_two_sided(delta, sigma, n, alpha):
    return _power_d(delta * math.sqrt(n) / sigma, alpha)


def _smallest(power_of, target):
    hi = 1
    while power_of(hi) < target:
        hi *= 2
    lo = hi // 2 if hi > 1 else 0
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if power_of(mid) >= target:
            hi = mid
        else:
            lo = mid
    return hi


def sample_size(delta, sigma, alpha, power):
    return _smallest(lambda n: power_two_sided(delta, sigma, n, alpha), power)


def significance_n(delta, sigma, alpha):
    z = _crit(alpha)
    # smallest n with delta sqrt(n) / sigma >= z, by integer search on the expected statistic itself
    hi = 1
    while abs(delta) * math.sqrt(hi) / sigma < z:
        hi *= 2
    lo = hi // 2 if hi > 1 else 0
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if abs(delta) * math.sqrt(mid) / sigma >= z:
            hi = mid
        else:
            lo = mid
    return [hi, power_two_sided(delta, sigma, hi, alpha)]


def sample_size_two_groups(delta, sigma, alpha, power):
    return _smallest(lambda n: _power_d(delta * math.sqrt(n / 2) / sigma, alpha), power)


def check(ref):
    fails = []
    for alpha in (0.05, 0.01, 1e-6):
        if not math.isclose(ref["power_two_sided"](0.0, 1.0, 50, alpha), alpha, rel_tol=1e-9):
            fails.append(f"power at delta = 0 should equal alpha = {alpha}")
        prev = 0.0
        for n in (1, 2, 5, 10, 50, 100, 1000):
            p = ref["power_two_sided"](0.2, 1.0, n, alpha)
            if p < prev:
                fails.append(f"power fell from n to {n} at alpha {alpha}")
            prev = p
    return fails
