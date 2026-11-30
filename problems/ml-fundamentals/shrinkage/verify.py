"""Independent oracle for shrinkage.

- MSE: replace the sample mean (or each least-squares coefficient) by a two-point distribution with the right mean
  and variance (centre +- standard error, probability 1/2 each) and average the squared error over the two points,
  in 50-digit decimals; for ridge, sum over the coefficients;
- best c: the vertex of the exact quadratic MSE(c) from three exact evaluations;
- best lambda: bisection on the sign of an exact secant slope of the total MSE as a function of lambda (with a
  1e-18 step, in exact fractions), not the formula p sigma^2 / sum beta^2; None when every beta is zero.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def _d(x):
    return D(repr(float(x)))


def shrinkage_mse(mu, sigma, n, c):
    with localcontext() as ctx:
        ctx.prec = 50
        m, s, cc = _d(mu), _d(sigma) / D(n).sqrt(), _d(c)
        return float(((cc * (m + s) - m) ** 2 + (cc * (m - s) - m) ** 2) / 2)


def _mse_exact(mu, sigma, n, c):
    mu, var = F(mu), F(sigma) ** 2 / n
    return (c * mu - mu) ** 2 + c * c * var       # bias^2 + variance of c xbar


def best_shrinkage(mu, sigma, n):
    q = lambda c: _mse_exact(mu, sigma, n, F(c))
    q0, q1, q2 = q(0), q(1), q(2)
    curv = (q2 - 2 * q1 + q0) / 2
    return float(-(q1 - q0 - curv) / (2 * curv))


def ridge_mse_orthonormal(beta, sigma, lam):
    with localcontext() as ctx:
        ctx.prec = 50
        s, k = _d(sigma), 1 / (1 + _d(lam))
        total = D(0)
        for b in beta:
            B = _d(b)
            total += ((k * (B + s) - B) ** 2 + (k * (B - s) - B) ** 2) / 2
        return float(total)


def best_lambda(beta, sigma):
    B = [F(b) for b in beta]
    if all(b == 0 for b in B):
        return None
    s2 = F(sigma) ** 2
    mse = lambda lam: sum((b / (1 + lam) - b) ** 2 + s2 / (1 + lam) ** 2 for b in B)
    eps = F(1, 10 ** 18)
    lo, hi = F(0), F(1)
    while mse(hi + eps) < mse(hi):
        hi *= 2
    for _ in range(200):
        mid = (lo + hi) / 2
        if mse(mid + eps) < mse(mid):
            lo = mid
        else:
            hi = mid
    return float((lo + hi) / 2)
