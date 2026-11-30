"""Independent oracle for the capacity problem: numerical optimisation and bisection instead of closed forms.

In 40-digit decimals. impact_coefficient prices the actual trades at A = 1 dollar and at A = 10^6 dollars name by
name (Q * Y sigma sqrt(Q / V) per trade, m trades a year) and checks they scale as A^1.5 before returning the ratio.
capacity maximises net(A) = (alpha - c) A - K A^1.5 by golden-section search over A (in the variable sqrt(A), on
[0, 2 (alpha - c)/K]) and finds the break-even AUM by bisection on net(A) = 0. allocate bisects on the multiplier mu
(the marginal net alpha of the last dollar) until sum_i x_i(mu) = A, with x_i(mu) = ((a_i - mu)+ / (1.5 k_i))^2, and
then checks the KKT conditions. check() tests on the reference that no feasible pairwise transfer of capital
improves its allocation.
"""
from decimal import Decimal as D, localcontext


def _d(x):
    return D(repr(float(x)))


def impact_coefficient(trade_fracs, vols, volumes, y_coef, rebalances):
    with localcontext() as c:
        c.prec = 40
        def cost(A):
            tot = D(0)
            for th, s, v in zip(trade_fracs, vols, volumes):
                q = _d(th) * A
                tot += q * _d(y_coef) * _d(s) * (q / _d(v)).sqrt()
            return tot * _d(rebalances)
        k1, k2 = cost(D(1)), cost(D(10) ** 6) / D(10) ** 9
        assert abs(k1 - k2) <= D(10) ** -30 * abs(k1)
        return float(k1)


def capacity(alpha, linear_cost, k):
    with localcontext() as c:
        c.prec = 40
        e, K = _d(alpha) - _d(linear_cost), _d(k)
        if e <= 0:
            return None
        net = lambda r: e * r * r - K * r * r * r          # in r = sqrt(A)
        lo, hi = D(0), 2 * e / K
        g = (D(5).sqrt() - 1) / 2
        x1, x2 = hi - g * (hi - lo), lo + g * (hi - lo)
        f1, f2 = net(x1), net(x2)
        while hi - lo > D(10) ** -30 * (e / K):
            if f1 > f2:
                hi, x2, f2 = x2, x1, f1
                x1 = hi - g * (hi - lo)
                f1 = net(x1)
            else:
                lo, x1, f1 = x1, x2, f2
                x2 = lo + g * (hi - lo)
                f2 = net(x2)
        r = (lo + hi) / 2
        a_lo, a_hi = r, 4 * e / K                            # net > 0 at r, < 0 at 4e/K
        for _ in range(300):
            mid = (a_lo + a_hi) / 2
            if net(mid) > 0:
                a_lo = mid
            else:
                a_hi = mid
        return [float(r * r), float(net(r)), float(((a_lo + a_hi) / 2) ** 2)]


def allocate(aum, alphas, ks):
    with localcontext() as c:
        c.prec = 40
        A = _d(aum)
        a, k = [_d(x) for x in alphas], [_d(x) for x in ks]
        if A == 0:
            return [0.0] * len(a)
        x = lambda mu: [max(ai - mu, D(0)) ** 2 / (D("2.25") * ki * ki) for ai, ki in zip(a, k)]
        hi = max(a)
        lo = hi - 1
        while sum(x(lo)) < A:
            lo = hi - 2 * (hi - lo)
        for _ in range(400):
            mid = (lo + hi) / 2
            if sum(x(mid)) > A:
                lo = mid
            else:
                hi = mid
        mu = (lo + hi) / 2
        out = x(mu)
        for ai, xi in zip(a, out):        # KKT: inactive strategies have alpha <= mu
            assert xi > 0 or ai <= mu
        return [float(v) for v in out]


def check(ref):
    import random
    rng = random.Random(51)
    fails = []
    for trial in range(30):
        n = rng.randint(2, 8)
        a = [rng.uniform(0.005, 0.2) for _ in range(n)]
        k = [10 ** rng.uniform(-7, -4) for _ in range(n)]
        A = 10 ** rng.uniform(3, 10)
        x = ref["allocate"](A, a, k)
        f = lambda v: sum(ai * vi - ki * vi ** 1.5 for ai, ki, vi in zip(a, k, v))
        if abs(sum(x) - A) > 1e-9 * A:
            fails.append(f"allocation does not spend the budget (trial {trial})")
        for _ in range(40):
            i, j = rng.sample(range(n), 2)
            d = min(x[i], A * 1e-4) * rng.random()
            v = list(x)
            v[i] -= d
            v[j] += d
            if f(v) > f(x) + 1e-9 * abs(f(x)) + 1e-12:
                fails.append(f"moving capital between strategies improves the allocation (trial {trial})")
                break
    return fails
