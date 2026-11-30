"""Independent oracle for normal-quantile: its own erf and erfc in 60-digit decimals, no math library.

- erf(t) by its Taylor series, 2/sqrt(pi) sum (-1)^n t^(2n+1) / (n! (2n+1)), for t < 3 (extra digits absorb the
  alternating terms); erfc(t) for t >= 3 by the continued fraction
      erfc(t) = exp(-t^2) / sqrt(pi) * 1 / (t + (1/2) / (t + 1 / (t + (3/2) / (t + 2 / (t + ...))))),
  evaluated with the modified Lentz method;
- Phi(x) = erfc(-x / sqrt 2) / 2; quantiles by bisection on Phi(z) = p (p taken exactly as given);
- P(|Z| <= k) = erf(k / sqrt 2); two_sided_z by bisection on it.
"""
from decimal import Decimal as D, localcontext

PI = D("3.14159265358979323846264338327950288419716939937510582097494459")


def _erf_series(t):
    total, term, n = D(0), t, 0                    # term = (-1)^n t^(2n+1) / n!
    while True:
        add = term / (2 * n + 1)
        total += add
        if abs(add) < D("1e-70"):
            break
        n += 1
        term = -term * t * t / n
    return 2 / PI.sqrt() * total


def _erfc_cf(t):
    tiny = D("1e-200")
    f = t if t != 0 else tiny
    C, Dd = f, D(0)
    k = 1
    while True:
        a = D(k) / 2                                # partial numerators 1/2, 1, 3/2, 2, ...
        Dd = t + a * Dd
        Dd = tiny if Dd == 0 else Dd
        C = t + a / C
        C = tiny if C == 0 else C
        Dd = 1 / Dd
        delta = C * Dd
        f *= delta
        if abs(delta - 1) < D("1e-55"):
            break
        k += 1
        if k > 100000:
            break
    return (-(t * t)).exp() / PI.sqrt() / f


def _erfc(t):
    if t < 0:
        return 2 - _erfc(-t)
    return 1 - _erf_series(t) if t < 3 else _erfc_cf(t)


def _erf(t):
    return _erf_series(t) if abs(t) < 3 else 1 - _erfc(t)


def _phi(x):
    return _erfc(-x / D(2).sqrt()) / 2


def normal_cdf(x):
    with localcontext() as c:
        c.prec = 60
        return float(_phi(D(repr(float(x)))))


def _bisect(g, target, lo=D(-40), hi=D(40)):
    for _ in range(220):
        mid = (lo + hi) / 2
        if g(mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def normal_quantile(p):
    with localcontext() as c:
        c.prec = 60
        return float(_bisect(_phi, D(p)))              # D(p) of a float is its exact binary value


def prob_within(k):
    with localcontext() as c:
        c.prec = 60
        return float(_erf(D(repr(float(k))) / D(2).sqrt()))


def two_sided_z(confidence):
    with localcontext() as c:
        c.prec = 60
        return float(_bisect(lambda z: _erf(z / D(2).sqrt()), D(confidence), D(0), D(40)))
