"""Optimal symmetric entry/exit bands for an OU spread, by first-passage times.

Strategy: always hold one unit, long below the mean and short above it. Go long when X hits mu - a, hold until X
hits mu + a, then reverse to short and hold until mu - a, and so on. Each leg earns 2a and pays one cost c, and by
symmetry each leg lasts as long, in expectation, as the passage from mu - a to mu + a. Long-run profit per unit time
is (renewal-reward) R(a) = (2a - c) / E[tau_a].

Passage time. Scale y = (x - mu) / s with s = sigma / sqrt(2 kappa) and time by kappa: dY = -Y dt + sqrt(2) dW, with
generator f'' - y f'. T(y) = E_y[time to reach b] solves T'' - y T' = -1, T(b) = 0, T' e^{-y^2/2} -> 0 at -inf, so
T'(y) = -sqrt(2 pi) e^{y^2/2} Phi(y) and T(-A) = sqrt(2 pi) int_{-A}^{A} e^{w^2/2} Phi(w) dw. Pairing w with -w
(Phi(w) + Phi(-w) = 1) leaves sqrt(2 pi) int_0^A e^{w^2/2} dw = pi erfi(A / sqrt 2). In calendar time
    E[tau_a] = (pi / kappa) erfi(u),     u = a sqrt(kappa) / sigma.
Optimum. With c' = c sqrt(kappa) / sigma, dR/da = 0 becomes u - F(u) = c'/2, where F(u) = e^{-u^2} int_0^u e^{t^2} dt
is Dawson's function. u - F(u) increases from 0 (derivative 2 u F(u) > 0), so there is one root for every c > 0;
and at the root R* = sigma sqrt(kappa / pi) e^{-u*^2}.
erfi and F come from the series int_0^u e^{t^2} dt = sum u^(2k+1) / (k! (2k+1)) (positive terms, no cancellation);
the root by safeguarded Newton.

Time O(u^2) per series evaluation; O(log(1/eps)) Newton steps. Space O(1).
"""
import math


def _int_exp_sq(u):
    """int_0^u exp(t^2) dt by its Taylor series."""
    term, k, tot, u2 = u, 0, 0.0, u * u
    while True:
        add = term / (2 * k + 1)
        tot += add
        if add < 1e-17 * tot:
            return tot
        k += 1
        term *= u2 / k


def _dawson(u):
    return math.exp(-u * u) * _int_exp_sq(u)


def passage_time(a, kappa, sigma):
    u = a * math.sqrt(kappa) / sigma
    return 2 * math.sqrt(math.pi) * _int_exp_sq(u) / kappa       # (pi / kappa) erfi(u)


def profit_rate(a, cost, kappa, sigma):
    return (2 * a - cost) / passage_time(a, kappa, sigma)


def optimal_band(cost, kappa, sigma):
    target = cost * math.sqrt(kappa) / sigma / 2
    g = lambda u: u - _dawson(u) - target
    lo, hi = 0.0, max(1.0, target + 1.0)
    while g(hi) < 0:
        hi *= 2
    u = (lo + hi) / 2
    for _ in range(200):
        val = g(u)
        if val < 0:
            lo = u
        else:
            hi = u
        d = 2 * u * _dawson(u)
        nu = u - val / d if d > 0 else (lo + hi) / 2
        if not lo < nu < hi:
            nu = (lo + hi) / 2
        if abs(nu - u) <= 1e-16 * u:
            u = nu
            break
        u = nu
    a = u * sigma / math.sqrt(kappa)
    return [a, sigma * math.sqrt(kappa / math.pi) * math.exp(-u * u)]
