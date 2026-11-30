"""Independent oracle for the holding-period problem: direct optimisation, no first-order condition.

Continuous: g(H) = (alpha0 tau (1 - e^{-H/tau}) - c) / H is maximised by golden-section search in 40-digit decimals
over (0, 200 tau] (g is unimodal), to a relative width of 1e-25; the optimum's value is g there. A sup of g that is
not positive means None. Discrete: every whole period H = 1, 2, ... is evaluated in decimals, stopping once even
the cost-free bound alpha0 / ((1 - rho) H) falls below the best value found; the first H with the largest value
wins (ties to the shorter period). check() verifies the reference's optimality condition: at its H*, the instant
alpha alpha0 e^{-H*/tau} equals the net rate g(H*).
"""
from decimal import Decimal as D, localcontext


def _dec(v):
    return D(repr(float(v)))


def optimal_holding(alpha0, tau, cost):
    with localcontext() as c:
        c.prec = 40
        a, t, k = _dec(alpha0), _dec(tau), _dec(cost)
        if a * t - k <= 0:
            return None
        g = lambda h: (a * t * (1 - (-h / t).exp()) - k) / h
        phi = (D(5).sqrt() - 1) / 2
        lo, hi = D(0), 200 * t
        x1, x2 = hi - phi * (hi - lo), lo + phi * (hi - lo)
        f1, f2 = g(x1), g(x2)
        while hi - lo > D(10) ** -25 * hi:
            if f1 > f2:
                hi, x2, f2 = x2, x1, f1
                x1 = hi - phi * (hi - lo)
                f1 = g(x1)
            else:
                lo, x1, f1 = x1, x2, f2
                x2 = lo + phi * (hi - lo)
                f2 = g(x2)
        h = (lo + hi) / 2
        val = g(h)
        return None if val <= 0 else [float(h), float(val)]


def best_rebalance_period(alpha0, rho, cost):
    with localcontext() as c:
        c.prec = 40
        a, r, k = _dec(alpha0), _dec(rho), _dec(cost)
        best, best_h, gross, h = None, None, D(0), 0
        while True:
            h += 1
            gross += a * r ** (h - 1)
            val = (gross - k) / h
            if best is None or val > best:
                best, best_h = val, h
            if a / ((1 - r) * h) < best or h > 10 ** 6:
                break
        return None if best <= 0 else [best_h, float(best)]


def check(ref):
    import math
    import random
    rng = random.Random(2)
    fails = []
    for trial in range(30):
        a0, tau = rng.uniform(1e-4, 1e-2), rng.uniform(0.2, 100)
        c = a0 * tau * rng.uniform(1e-6, 0.99)
        h, g = ref["optimal_holding"](a0, tau, c)
        if abs(a0 * math.exp(-h / tau) - g) > 1e-9 * g:
            fails.append(f"at H* the instant alpha differs from the net rate (trial {trial})")
    return fails
