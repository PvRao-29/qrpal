"""Independent oracle for Maximum Likelihood by Hand: no closed forms.

Each MLE is found numerically, as the zero of the score (the derivative of the log-likelihood, written out term by
term from the density) by bisection in 50-digit decimal arithmetic. The score is used rather than the likelihood
itself because the likelihood is too flat near its peak to locate the maximiser to 1e-9. Maxima on the boundary
(all ones for the Bernoulli, a zero variance) come out as the bisection running to the end of the interval.
The normal is maximised in two steps: mu solves its own score equation (which does not involve sigma), then
sigma^2 solves its score equation at that mu. The log-likelihood is the sum of the log of each observation's
density, evaluated one at a time.
"""
from decimal import Decimal as D, localcontext, Context

CTX = Context(prec=50)


def _root(score, lo, hi, iters=400):
    """The point in [lo, hi] where a decreasing score crosses zero (or the end it runs to)."""
    lo, hi = D(lo), D(hi)
    for _ in range(iters):
        mid = (lo + hi) / 2
        if score(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def mle_bernoulli(xs):
    if not xs:
        return None
    with localcontext(CTX):
        k, n = D(sum(xs)), D(len(xs))
        # score of p: k / p - (n - k) / (1 - p); on the open interval, guarded at the ends
        def s(p):
            if p <= 0:
                return D(1)
            if p >= 1:
                return D(-1)
            return k / p - (n - k) / (1 - p) if not (k == n and p < 1) else D(1)
        return float(_root(s, 0, 1))


def mle_exponential(xs):
    if not xs:
        return None
    with localcontext(CTX):
        tot = sum(D(repr(x)) if isinstance(x, float) else D(x) for x in xs)
        n = D(len(xs))
        return float(_root(lambda lam: n / lam - tot if lam > 0 else D(1), 0, D(10) ** 12))


def mle_normal(xs):
    if not xs:
        return None
    with localcontext(CTX):
        q = [D(repr(x)) if isinstance(x, float) else D(x) for x in xs]
        span = max(abs(x) for x in q) + 1
        mu = _root(lambda m: sum(x - m for x in q), -span, span)
        ss = sum((x - mu) ** 2 for x in q)
        n = D(len(q))
        # score of v = sigma^2: -n / (2v) + ss / (2 v^2); decreasing through its zero
        v = _root(lambda v: (-n / (2 * v) + ss / (2 * v * v)) if v > 0 else D(1) if ss > 0 else D(-1), 0, ss + 1)
        if ss == 0:
            v = D(0)
        return [float(mu), float(v)]


def normal_loglik(xs, mu, sigma):
    with localcontext(CTX):
        mu, sigma = D(repr(mu)) if isinstance(mu, float) else D(mu), D(repr(sigma)) if isinstance(sigma, float) else D(sigma)
        two_pi = 2 * D("3.14159265358979323846264338327950288419716939937510")
        total = D(0)
        for x in xs:
            x = D(repr(x)) if isinstance(x, float) else D(x)
            dens = (-(x - mu) ** 2 / (2 * sigma * sigma)).exp() / (sigma * two_pi.sqrt())
            total += dens.ln()
        return float(total)


def mle_uniform_width(xs):
    """The likelihood is theta^-n where every point fits under theta and zero elsewhere: it decreases in theta,
    so the answer is the smallest theta that fits every point. Found as the first sorted point that bounds all."""
    if not xs:
        return None
    for th in sorted(xs):
        if all(x <= th for x in xs):
            return float(th)


def check(ref):
    """At the reported MLE the normal log-likelihood beats nearby points."""
    import random
    rng, fails = random.Random(9), []
    for _ in range(10):
        xs = [rng.gauss(0, 3) for _ in range(rng.randint(2, 30))]
        mu, v = ref["mle_normal"](xs)
        best = ref["normal_loglik"](xs, mu, v ** 0.5)
        for dm, dv in [(0.01, 0), (-0.01, 0), (0, 0.01), (0, -0.01)]:
            if ref["normal_loglik"](xs, mu + dm, (v * (1 + dv)) ** 0.5) > best:
                fails.append("a neighbour of the normal MLE has a higher log-likelihood")
    return fails
