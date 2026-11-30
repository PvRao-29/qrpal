"""Independent oracle for momentum.

- heavy_ball: the second-order recurrence b_{k+1} = b_k + beta (b_k - b_{k-1}) - lr grad f(b_k) (b_{-1} = b_0 = 0),
  in exact fractions, instead of the velocity form;
- optimal tuning from the equal-ripple conditions: the best (lr, beta) puts both ends of the spectrum on the
  double-root boundary, 1 + beta - lr mu = 2 sqrt(beta) and 1 + beta - lr L = -2 sqrt(beta); with s = sqrt(beta)
  these give lr = 4 s / (L - mu) and 2 + 2 s^2 - lr (mu + L) = 0, solved for s by bisection (60 digits); the rate is
  then measured, as the largest spectral radius of the 2x2 iteration matrix over a fine grid of lambda in [mu, L];
- gradient descent's best rate: min over lr of max(|1 - lr mu|, |1 - lr L|) by bisection on lr; steps = log eps /
  log rate for each method.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def heavy_ball(X, y, lr, beta, steps):
    n, p = len(X), len(X[0])
    Xq, Y, a, bt = [[F(v) for v in r] for r in X], [F(v) for v in y], F(lr), F(beta)
    prev, cur = [F(0)] * p, [F(0)] * p
    for _ in range(steps):
        resid = [sum(x * c for x, c in zip(row, cur)) - yi for row, yi in zip(Xq, Y)]
        g = [sum(Xq[i][j] * resid[i] for i in range(n)) / n for j in range(p)]
        prev, cur = cur, [c + bt * (c - q) - a * gj for c, q, gj in zip(cur, prev, g)]
    return [float(v) for v in cur]


def _radius(lr, beta, lam):
    """Spectral radius of [[1 + beta - lr lam, -beta], [1, 0]] in 60-digit decimals: near the double root the radius
    depends on sqrt(discriminant), so double-precision rounding there would show up at 1e-8."""
    t = 1 + beta - lr * lam
    disc = t * t - 4 * beta
    if disc <= 0:
        return beta.sqrt()                         # complex pair (or double root): |z|^2 = beta
    return (abs(t) + disc.sqrt()) / 2


def _tuning(mu, L):
    if mu == L:
        return 1 / D(repr(float(L))), D(0)
    with localcontext() as c:
        c.prec = 60
        M, LL = D(repr(float(mu))), D(repr(float(L)))
        g = lambda s: 2 + 2 * s * s - 4 * s / (LL - M) * (M + LL)
        lo, hi = D(0), D(1)                       # g(0) = 2 > 0, g(1) < 0 whenever mu < L
        for _ in range(220):
            mid = (lo + hi) / 2
            if g(mid) > 0:
                lo = mid
            else:
                hi = mid
        s = (lo + hi) / 2
        return 4 * s / (LL - M), s * s


def _hb_rate(mu, L):
    with localcontext() as c:
        c.prec = 60
        lr, beta = _tuning(mu, L)
        M, LL = D(repr(float(mu))), D(repr(float(L)))
        rate = max(_radius(lr, beta, M + (LL - M) * i / 4000) for i in range(4001))
        return float(lr), float(beta), float(rate)


def optimal_heavy_ball(mu, L):
    return list(_hb_rate(mu, L))


def _gd_rate(mu, L):
    lo, hi = 0.0, 2.0 / L
    for _ in range(200):
        mid = (lo + hi) / 2
        if abs(1 - mid * mu) > abs(1 - mid * L):
            lo = mid
        else:
            hi = mid
    a = (lo + hi) / 2
    return max(abs(1 - a * mu), abs(1 - a * L))


def gd_vs_momentum_steps(mu, L, eps):
    import math
    return [math.log(eps) / math.log(_gd_rate(mu, L)), math.log(eps) / math.log(_hb_rate(mu, L)[2])]


TOLERANCE = {"rtol": 1e-8, "atol": 1e-12}
