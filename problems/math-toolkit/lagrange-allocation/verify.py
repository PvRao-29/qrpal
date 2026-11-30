"""Independent oracle for lagrange-allocation: solve the first-order conditions numerically, at 60 digits.

- log utility: a_i / x_i = lam p_i gives x_i(lam) = a_i / (lam p_i); lam is found by bisection on the budget
  constraint sum p_i x_i(lam) = B (on a log scale), not from the closed form;
- shadow price: the derivative of the optimal value V(B) = sum a_i ln x_i*(B), by a central difference with a tiny
  step at 60 digits (the multiplier is not read off);
- minimum variance: 2 s_i^2 w_i = mu gives w_i(mu) = mu / (2 s_i^2); mu by bisection on sum w_i = 1.
"""
from decimal import Decimal as D, localcontext


def _d(x):
    return D(repr(float(x)))


def _bisect_scale(g, target):
    """Find t > 0 with g(t) = target for g decreasing in t, by bisection on log t."""
    lo, hi = D(-200), D(200)
    for _ in range(400):
        mid = (lo + hi) / 2
        if g(mid.exp()) > target:
            lo = mid
        else:
            hi = mid
    return ((lo + hi) / 2).exp()


def _alloc(a, p, B):
    A, P = [_d(x) for x in a], [_d(x) for x in p]
    lam = _bisect_scale(lambda l: sum(ai / l for ai in A), B)       # sum p_i x_i = sum a_i / lam
    return [ai / (lam * pi) for ai, pi in zip(A, P)]


def log_allocation(a, p, budget):
    with localcontext() as c:
        c.prec = 60
        return [float(x) for x in _alloc(a, p, _d(budget))]


def shadow_price(a, p, budget):
    with localcontext() as c:
        c.prec = 60
        A, B, h = [_d(x) for x in a], _d(budget), D("1e-25")
        V = lambda b: sum(ai * x.ln() for ai, x in zip(A, _alloc(a, p, b)))
        return float((V(B + h) - V(B - h)) / (2 * h))


def min_variance_weights(sds):
    with localcontext() as c:
        c.prec = 60
        S = [_d(s) for s in sds]
        mu = 1 / _bisect_scale(lambda t: sum(1 / (2 * s * s * t) for s in S), D(1))
        return [float(mu / (2 * s * s)) for s in S]
