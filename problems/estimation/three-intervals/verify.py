"""Independent oracle for the three intervals, in 60-digit decimal arithmetic.

Wald: the formula in decimal (it is a direct definition). Score: no quadratic formula; each end is found by
bisection on p itself for the defining inequality (p_hat - p)^2 <= z^2 p (1 - p) / n. Likelihood ratio: bisection on p
(not on its logarithm) for 2 [l(p_hat) - l(p)] = z^2, with the log-likelihood evaluated directly in decimal.
Bisection runs until the bracket is far below one part in 10^20 of the root. check() tests that the score and
likelihood intervals contain p_hat, lie in [0, 1], and that swapping k and n - k mirrors them."""
from decimal import Decimal, Context, localcontext

CTX = Context(prec=60)


def wald_interval(k, n, z):
    with localcontext(CTX):
        p, Z = Decimal(k) / n, Decimal(z)
        h = Z * (p * (1 - p) / n).sqrt()
        return [float(p - h), float(p + h)]


def _root(inside, a, b):
    """a is inside the set, b is outside (or the other way round): bisect on p in decimal."""
    with localcontext(CTX):
        for _ in range(260):
            m = (a + b) / 2
            if inside(m):
                a = m
            else:
                b = m
        return (a + b) / 2


def score_interval(k, n, z):
    with localcontext(CTX):
        p, Z2 = Decimal(k) / n, Decimal(z) ** 2
        inside = lambda q: (p - q) ** 2 <= Z2 * q * (1 - q) / n
        lo = Decimal(0) if k == 0 else _root(inside, p, Decimal(0))
        hi = Decimal(1) if k == n else _root(inside, p, Decimal(1))
        return [float(lo), float(hi)]


def lr_interval(k, n, z):
    with localcontext(CTX):
        p, Z2 = Decimal(k) / n, Decimal(z) ** 2

        def loglik(q):
            out = Decimal(0)
            if k:
                out += k * q.ln()
            if n - k:
                out += (n - k) * (1 - q).ln()
            return out

        top = loglik(p)
        inside = lambda q: 0 < q < 1 and 2 * (top - loglik(q)) <= Z2
        lo = Decimal(0) if k == 0 else _root(inside, p, Decimal(0))
        hi = Decimal(1) if k == n else _root(inside, p, Decimal(1))
        return [float(lo), float(hi)]


def check(ref):
    import random
    rng = random.Random(4)
    fails = []
    for trial in range(200):
        n = rng.choice([1, 5, 30, 1000, 10 ** 7])
        k = rng.randint(0, n)
        z = rng.uniform(0.5, 4)
        for name in ("score_interval", "lr_interval"):
            lo, hi = ref[name](k, n, z)
            lo2, hi2 = ref[name](n - k, n, z)
            if not (0 <= lo <= k / n <= hi <= 1):
                fails.append(f"{name}({k}, {n}, {z}) = {[lo, hi]} does not contain p_hat inside [0, 1]")
            if abs(lo - (1 - hi2)) > 1e-12 or abs(hi - (1 - lo2)) > 1e-12:
                fails.append(f"{name} is not mirrored by k -> n - k (trial {trial})")
    return fails
