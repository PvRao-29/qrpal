"""Common-value second-price auction with V = average of n Uniform(0, 1) signals.

Equilibrium. In a second-price auction your bid only matters when it ties with the best rival bid, i.e. when the
best rival signal Y equals yours. Bidding v(s) = E[V | s_i = s, Y = s] makes you win exactly when winning is
profitable given the price. Given Y = y, the other n - 2 signals are uniform on [0, y] (mean y/2), so
    E[V | s_i = x, Y = y] = (x + y + (n - 2) y/2) / n = x/n + y/2,     b(s) = s/n + s/2 = (n + 2) s / (2n).
Naive bid: E[V | s] = s/n + (n - 1)/(2n).

Profit. Both strategies are linear, b(t) = alpha t + gamma. Bidder 1 with signal x wins iff Y < psi(x) =
(alpha_m x + gamma_m - gamma_o) / alpha_o, pays alpha_o Y + gamma_o and gets value with conditional mean x/n + Y/2.
Y has density (n-1) y^(n-2), so with Z = clip(psi(x), 0, 1)
    E[profit | x] = (x/n - gamma_o) Z^(n-1) + (1/2 - alpha_o) (n-1)/n Z^n,
a polynomial in x on each of at most three pieces (Z = 0, Z = psi(x), Z = 1). Integrate exactly in fractions.

Time O(n^2) (expanding (p x + q)^n), space O(n).
"""
from fractions import Fraction as Fr
from math import comb


def _coef(strategy, n):
    if strategy == "naive":
        return Fr(1, n), Fr(n - 1, 2 * n)
    if strategy == "equilibrium":
        return Fr(n + 2, 2 * n), Fr(0)
    raise ValueError(strategy)


def equilibrium_bid(s, n):
    return (n + 2) * s / (2 * n)


def _int_poly(c, a, b):
    """Integral over [a, b] of sum_k c[k] x^k."""
    return sum(ck * (b ** (k + 1) - a ** (k + 1)) / (k + 1) for k, ck in enumerate(c))


def _pow_lin(p, q, k):
    """Coefficients of (p x + q)^k."""
    return [comb(k, j) * p ** j * q ** (k - j) for j in range(k + 1)]


def _mul(a, b):
    out = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def _add(a, b):
    m = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(m)]


def expected_profit(n, mine, others):
    am, gm = _coef(mine, n)
    ao, go = _coef(others, n)
    p, q = am / ao, (gm - go) / ao                       # psi(x) = p x + q, p > 0
    lead = [-go, Fr(1, n)]                               # x/n - gamma_o
    c1 = (Fr(1, 2) - ao) * Fr(n - 1, n)
    x0, x1 = -q / p, (1 - q) / p                         # psi = 0 and psi = 1
    total = Fr(0)
    lo, hi = max(Fr(0), x0), min(Fr(1), x1)
    if lo < hi:                                          # middle piece: Z = p x + q
        poly = _add(_mul(lead, _pow_lin(p, q, n - 1)), [c1 * v for v in _pow_lin(p, q, n)])
        total += _int_poly(poly, lo, hi)
    lo = max(Fr(0), x1)
    if lo < 1:                                           # Z = 1
        total += _int_poly(_add(lead, [c1]), lo, Fr(1))
    return float(total)
