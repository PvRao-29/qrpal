"""Independent oracle for kelly: maximise the expected log growth numerically (60-digit decimals), no closed forms.

- two outcomes (+gain w.p. p, -loss otherwise; binary is gain = b, loss = 1): bisection for the zero of the
  derivative of p log(1 + f g) + (1 - p) log(1 - f l) on [0, 1/l), clipped at 0 (no taking the other side);
- continuous: bisection for the zero of d/df (mu f - sigma^2 f^2 / 2), the growth rate of a log-normal position;
- empirical: Newton's method on g'(f) = mean of r / (1 + f r), safeguarded to stay inside the bracket where every
  1 + f r > 0 (the reference bisects), with the statement's 0 and None rules.
"""
from decimal import Decimal as D, localcontext


def _d(x):
    return D(repr(float(x)))


def _bisect(fp, lo, hi):
    for _ in range(250):
        mid = (lo + hi) / 2
        if fp(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def kelly_two_outcome(p, gain, loss):
    with localcontext() as c:
        c.prec = 60
        P, G, L = _d(p), _d(gain), _d(loss)
        fp = lambda f: P * G / (1 + f * G) - (1 - P) * L / (1 - f * L)
        if fp(D(0)) <= 0:
            return 0.0
        return float(_bisect(fp, D(0), 1 / L * (1 - D("1e-40"))))


def kelly_binary(p, b):
    return kelly_two_outcome(p, b, 1.0)


def kelly_continuous(mu, sigma):
    with localcontext() as c:
        c.prec = 60
        M, S = _d(mu), _d(sigma)
        fp = lambda f: M - S * S * f
        return float(_bisect(fp, -D(10) ** 6, D(10) ** 6))


def empirical_kelly(returns):
    with localcontext() as c:
        c.prec = 60
        R = [_d(r) for r in returns]
        if sum(R) <= 0:
            return 0.0
        worst = min(R)
        if worst >= 0:
            return None
        lo, hi = D(0), -1 / worst
        g1 = lambda f: sum(r / (1 + f * r) for r in R)
        g2 = lambda f: -sum(r * r / (1 + f * r) ** 2 for r in R)
        f = hi / 2
        for _ in range(500):
            v = g1(f)
            if v > 0:
                lo = f
            else:
                hi = f
            step = f - v / g2(f)
            f = step if lo < step < hi else (lo + hi) / 2
            if hi - lo < D("1e-45"):
                break
        return float(f)


TOLERANCE = {"rtol": 1e-8, "atol": 1e-12}
