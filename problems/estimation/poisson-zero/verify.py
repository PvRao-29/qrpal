"""Independent oracle for the Poisson-zero problem.

rb_zero and rb_pk: exact rational arithmetic, C(T, k) (n - 1)^(T - k) / n^T with integers, divided once
(Python's int / int is correctly rounded), so no logarithm or lgamma is involved.

zero_estimator_variances: nothing is taken from the closed forms. The variance of the Rao-Blackwellised estimator
is the sum over T ~ Poisson(n lambda) of P(T) ((1 - 1/n)^T - e^-lambda)^2, in 60-digit decimal arithmetic; the
indicator's variance is p (1 - p) with p = e^-lambda in decimal; the Cramer-Rao bound is g'(lambda)^2 / (n I), with
g' a high-precision central difference of e^-lambda and the Fisher information I = sum_x P(x) (x / lambda - 1)^2
summed over the Poisson pmf. Tests whose n lambda is too large to sum are skipped (covers).

check() tests unbiasedness of the reference's estimators directly: the expectation of rb_zero and rb_pk over the
distribution of T equals e^-lambda and e^-lambda lambda^k / k!."""
import math
from decimal import Decimal, Context, localcontext

CTX = Context(prec=60, Emin=-10 ** 6, Emax=10 ** 6)


def covers(test):
    if test["call"] == "zero_estimator_variances":
        lam, n = test["args"]
        return n * lam <= 5000 and lam <= 400
    return True


def rb_zero(xs):
    return rb_pk(xs, 0)


def rb_pk(xs, k):
    if not xs:
        return None
    n, T = len(xs), sum(xs)
    if k > T:
        return 0.0
    return math.comb(T, k) * (n - 1) ** (T - k) / n ** T


def _poisson_terms(mu):
    """(t, P(T = t)) for T ~ Poisson(mu), in decimal, until the remaining mass is negligible."""
    with localcontext(CTX):
        mu = Decimal(mu)
        p = (-mu).exp()
        t = 0
        top = int(mu + 60 * mu.sqrt() + 80)
        while t <= top:
            yield t, p
            t += 1
            p = p * mu / t


def zero_estimator_variances(lam, n):
    with localcontext(CTX):
        L = Decimal(lam)
        g = (-L).exp()
        naive = g * (1 - g)
        r = 1 - Decimal(1) / n
        rb = sum(p * ((r ** t if t else Decimal(1)) - g) ** 2 for t, p in _poisson_terms(n * L))
        h = Decimal("1e-25")
        dg = ((-(L + h)).exp() - (-(L - h)).exp()) / (2 * h)
        info = sum(p * (Decimal(x) / L - 1) ** 2 for x, p in _poisson_terms(L))
        crb = dg * dg / (n * info)
        return [float(naive), float(rb), float(crb)]


def check(ref):
    fails = []
    for lam, n, k in ((0.7, 3, 0), (2.5, 10, 2), (0.05, 40, 1), (6.0, 2, 4), (1.3, 1, 0)):
        with localcontext(CTX):
            got0 = got_k = Decimal(0)
            for t, p in _poisson_terms(n * lam):
                xs = [t] + [0] * (n - 1)
                got0 += p * Decimal(ref["rb_zero"](xs))
                got_k += p * Decimal(ref["rb_pk"](xs, k))
            want0 = float((-Decimal(lam)).exp())
            want_k = math.exp(-lam) * lam ** k / math.factorial(k)
        if not math.isclose(float(got0), want0, rel_tol=1e-9):
            fails.append(f"rb_zero is not unbiased at lambda={lam}, n={n}: E = {float(got0)}, e^-lambda = {want0}")
        if not math.isclose(float(got_k), want_k, rel_tol=1e-9):
            fails.append(f"rb_pk(k={k}) is not unbiased at lambda={lam}, n={n}: E = {float(got_k)}, want {want_k}")
    return fails
