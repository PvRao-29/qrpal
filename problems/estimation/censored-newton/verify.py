"""Independent oracle for the censored-data MLEs, in 60-digit decimal arithmetic, using none of the reference's
derivatives.

Exponential: the log-likelihood d log r - r sum t is maximised by bisection on the sign of a high-precision central
difference of the log-likelihood itself; the standard error is 1 / sqrt(-l''), with l'' a second central difference.

Weibull: the full log-likelihood (density for failures, survival for censored units) is evaluated directly in
decimal. For each shape k the scale is profiled out with lam(k)^k = sum t^k / d; the shape is found by bisection on
the sign of the numerical derivative of that profile log-likelihood (no analytic score), and the observed
information is the negative of a numerical Hessian of the full log-likelihood in (k, lam), from second central
differences, inverted to give the standard errors. check() tests that the reference's estimate is a maximum: the
log-likelihood falls when either parameter is moved a little."""
import math
from decimal import Decimal, Context, localcontext

CTX = Context(prec=60, Emin=-10 ** 6, Emax=10 ** 6)


def _exp_ll(times, observed, r):
    d = sum(1 for o in observed if o)
    return d * r.ln() - r * sum(Decimal(t) for t in times)


def exponential_censored(times, observed):
    d = sum(1 for o in observed if o)
    if d == 0:
        return None
    with localcontext(CTX):
        h = Decimal("1e-25")
        ll = lambda r: _exp_ll(times, observed, r)
        lo, hi = Decimal("1e-300"), Decimal(1)
        while ll(hi + h * hi) > ll(hi - h * hi):
            hi *= 2
        for _ in range(400):
            mid = (lo + hi) / 2
            if ll(mid + h * mid) > ll(mid - h * mid):
                lo = mid
            else:
                hi = mid
        r = (lo + hi) / 2
        e = r * Decimal("1e-12")
        d2 = (ll(r + e) - 2 * ll(r) + ll(r - e)) / (e * e)
        return [float(r), float(1 / (-d2).sqrt())]


def _wb_ll(logs, observed, k, lam):
    """full Weibull log-likelihood in decimal, from the logs of the times."""
    le = lam.ln()
    out = Decimal(0)
    lk = k.ln()
    for x, o in zip(logs, observed):
        u = x - le
        if o:
            out += lk - le + (k - 1) * u
        out -= (k * u).exp()
    return out


def weibull_loglik(times, observed, shape, scale):
    with localcontext(CTX):
        logs = [Decimal(t).ln() for t in times]
        return float(_wb_ll(logs, observed, Decimal(shape), Decimal(scale)))


def weibull_censored(times, observed):
    d = sum(1 for o in observed if o)
    if d == 0:
        return None
    with localcontext(CTX):
        logs = [Decimal(t).ln() for t in times]
        if all(x == max(logs) for x, o in zip(logs, observed) if o):
            return None

        def lam_of(k):
            m = max(logs)
            s = sum((k * (x - m)).exp() for x in logs)
            return (m + (s / d).ln() / k).exp()

        prof = lambda k: _wb_ll(logs, observed, k, lam_of(k))
        h = Decimal("1e-30")
        rising = lambda k: prof(k * (1 + h)) > prof(k * (1 - h))
        lo, hi = Decimal("0.001"), Decimal(1)
        while not rising(lo):
            lo /= 2
        while rising(hi):
            hi *= 2
        for _ in range(170):
            mid = (lo + hi) / 2
            if rising(mid):
                lo = mid
            else:
                hi = mid
        k = (lo + hi) / 2
        lam = lam_of(k)
        ek, el = k * Decimal("1e-12"), lam * Decimal("1e-12")
        f = lambda a, b: _wb_ll(logs, observed, a, b)
        f0 = f(k, lam)
        hkk = (f(k + ek, lam) - 2 * f0 + f(k - ek, lam)) / (ek * ek)
        hll = (f(k, lam + el) - 2 * f0 + f(k, lam - el)) / (el * el)
        hkl = (f(k + ek, lam + el) - f(k + ek, lam - el) - f(k - ek, lam + el) + f(k - ek, lam - el)) / (4 * ek * el)
        a, b, c = -hkk, -hkl, -hll
        det = a * c - b * b
        return [float(k), float(lam), float((c / det).sqrt()), float((a / det).sqrt())]


def check(ref):
    import random
    rng = random.Random(6)
    fails = []
    for trial in range(30):
        n = rng.randint(3, 60)
        k0, lam0 = rng.uniform(0.4, 5), 10 ** rng.uniform(-3, 3)
        times = [lam0 * (-math.log(rng.random())) ** (1 / k0) for _ in range(n)]
        cens = [lam0 * rng.uniform(0.3, 3) for _ in range(n)]
        obs = [t <= c for t, c in zip(times, cens)]
        times = [min(t, c) for t, c in zip(times, cens)]
        res = ref["weibull_censored"](times, obs)
        if res is None:
            continue
        k, lam = res[0], res[1]
        best = ref["weibull_loglik"](times, obs, k, lam)
        for dk, dl in ((1.001, 1), (0.999, 1), (1, 1.001), (1, 0.999)):
            if ref["weibull_loglik"](times, obs, k * dk, lam * dl) > best + 1e-12 * abs(best):
                fails.append(f"moving away from the reported MLE raised the log-likelihood (trial {trial})")
                break
    return fails
