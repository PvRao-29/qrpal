"""Independent oracle for the tilted family, in 110-digit decimal arithmetic (exponent range wide enough that
e^(eta x) never overflows).

A(eta) is the log of the plain sum. The mean and the variance are NOT computed as weighted moments: they are the
first and second derivatives of A, taken by central finite differences in high precision (the exponential-family
identities A' = E[X], A'' = Var(X) are what the reference relies on, so the oracle uses them the other way
round). The log likelihood ratio is the sum over the individual observations of log p_eta1(x_i) - log p_eta0(x_i),
without using sufficiency. The MLE is found by bisection on the sign of the numerical derivative of that full
log likelihood. check() tests that the reference's MLE depends on the sample only through its sum."""
import math
from decimal import Decimal, Context, localcontext

CTX = Context(prec=110, Emin=-10 ** 9, Emax=10 ** 9)


def _A(values, weights, eta):
    with localcontext(CTX):
        e = Decimal(eta)
        return sum(Decimal(w) * (e * Decimal(x)).exp() for x, w in zip(values, weights)).ln()


def tilted_family(values, weights, eta):
    with localcontext(CTX):
        h1, h2 = Decimal("1e-30"), Decimal("1e-25")
        e = Decimal(eta)
        a0 = _A(values, weights, e)
        d1 = (_A(values, weights, e + h1) - _A(values, weights, e - h1)) / (2 * h1)
        d2 = (_A(values, weights, e + h2) - 2 * a0 + _A(values, weights, e - h2)) / (h2 * h2)
        return [float(a0), float(d1), float(d2)]


def _loglik(values, weights, xs, eta):
    """sum over the observations of log p_eta(x_i), grouped by value (each distinct log is taken once)."""
    with localcontext(CTX):
        a = _A(values, weights, eta)
        e = Decimal(eta)
        counts = {}
        for x in xs:
            counts[x] = counts.get(x, 0) + 1
        logw = {x: Decimal(wt).ln() for x, wt in zip(values, weights) if x in counts}
        return sum(c * (logw[x] + e * Decimal(x) - a) for x, c in counts.items())


def tilted_log_lr(values, weights, xs, eta1, eta0):
    with localcontext(CTX):
        return float(_loglik(values, weights, xs, Decimal(eta1)) - _loglik(values, weights, xs, Decimal(eta0)))


def tilted_mle(values, weights, xs):
    if not xs or len(values) < 2:
        return None
    if all(x == min(values) for x in xs) or all(x == max(values) for x in xs):
        return None
    with localcontext(CTX):
        h = Decimal("1e-40")
        rising = lambda e: _loglik(values, weights, xs, e + h) > _loglik(values, weights, xs, e - h)
        lo, hi = Decimal(-1), Decimal(1)
        while rising(lo) is False:
            lo *= 2
        while rising(hi):
            hi *= 2
        for _ in range(120):
            mid = (lo + hi) / 2
            if rising(mid):
                lo = mid
            else:
                hi = mid
        return float((lo + hi) / 2)


def check(ref):
    import random
    rng = random.Random(8)
    fails = []
    for trial in range(40):
        k = rng.randint(2, 8)
        values = sorted(rng.sample(range(-10, 11), k))
        weights = [rng.uniform(0.1, 5) for _ in values]
        n = rng.randint(2, 30)
        xs = [rng.choice(values) for _ in range(n)]
        total = sum(xs)
        # another sample of the same size and the same sum: move one unit between two observations if possible
        ys = list(xs)
        for i in range(n):
            for j in range(n):
                if i != j and ys[i] + 1 in values and ys[j] - 1 in values:
                    ys[i] += 1
                    ys[j] -= 1
                    break
            else:
                continue
            break
        assert sum(ys) == total
        a, b = ref["tilted_mle"](values, weights, xs), ref["tilted_mle"](values, weights, ys)
        if (a is None) != (b is None) or (a is not None and not math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)):
            fails.append(f"the MLE should depend on the sample only through its sum (trial {trial})")
    return fails
