"""Independent oracle for capped-allocation: water-filling on the multiplier, at 60 digits.

The KKT conditions say a_i / (2 sqrt(x_i)) = lam for every uncapped coordinate and x_i = cap_i where the cap binds,
so x_i(lam) = min(cap_i, a_i^2 / (4 lam^2)). The total spent is decreasing in lam; bisect on log(lam) until it equals
the budget. The marginal value dV/dB is that lam. (The reference sorts the strategies to decide which caps bind.)
"""
from decimal import Decimal as D, localcontext


def _solve(a, caps, budget):
    A, C, B = [D(repr(float(x))) for x in a], [D(repr(float(x))) for x in caps], D(repr(float(budget)))
    alloc = lambda lam: [min(c, ai * ai / (4 * lam * lam)) for ai, c in zip(A, C)]
    lo, hi = D(-300), D(300)                     # log(lam)
    for _ in range(400):
        mid = (lo + hi) / 2
        if sum(alloc(mid.exp())) > B:
            lo = mid
        else:
            hi = mid
    lam = ((lo + hi) / 2).exp()
    return alloc(lam), lam


def allocate(a, caps, budget):
    if budget > sum(caps):
        return None
    if budget == sum(caps):
        return [float(c) for c in caps]
    if budget == 0:
        return [0.0] * len(a)
    with localcontext() as c:
        c.prec = 60
        return [float(x) for x in _solve(a, caps, budget)[0]]


def marginal_value(a, caps, budget):
    if budget <= 0 or budget >= sum(caps):
        return None
    with localcontext() as c:
        c.prec = 60
        return float(_solve(a, caps, budget)[1])


def covers(t):
    return len(t["args"][0]) <= 500
