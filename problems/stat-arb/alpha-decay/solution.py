"""How long to hold a decaying alpha when every rebalance costs money.

Continuous: a signal formed at time 0 earns alpha(t) = alpha0 e^{-t/tau} per unit time while held. Rebalancing every
H (fresh signal, cost c per rebalance) earns per unit time
    g(H) = (alpha0 tau (1 - e^{-H/tau}) - c) / H.
g'(H) = 0  <=>  alpha0 e^{-H/tau} = g(H)  ("marginal alpha = average net alpha"). With x = H / tau and
k = c / (alpha0 tau) this is (1 + x) e^{-x} = 1 - k, i.e. x - log(1 + x) = -log(1 - k), which has one positive root
for 0 < k < 1 (the left side increases from 0); in Lambert-W form 1 + x = -W_{-1}(-(1 - k)/e). Solve it by Newton,
using the series of x - log(1 + x) for small x (the difference cancels catastrophically there: for tiny costs
x ~ sqrt(2k)). Then H* = tau x and g(H*) = alpha0 e^{-x}. For k >= 1 nothing is ever profitable: None.

Discrete: at lag l = 1, 2, ... the signal earns alpha0 rho^(l-1) per period, so holding H periods earns
alpha0 (1 - rho^H) / (1 - rho) and g(H) = (alpha0 (1 - rho^H)/(1 - rho) - c) / H. Its extension to real H is the
continuous problem with tau' = -1/log(rho) and alpha0' = alpha0 / ((1 - rho) tau'), and g is unimodal (numerator
concave, negative at 0), so the best integer is floor or ceil of the real optimum (at least 1); ties go to the
shorter period. None if no period has positive net alpha.

Time O(log(1/eps)), space O(1).
"""
import math


def _x_minus_log1p(x):
    if x < 0.05:
        s, term, k = 0.0, x * x, 2          # x - log(1+x) = x^2/2 - x^3/3 + x^4/4 - ...
        sign = 1.0
        while True:
            add = sign * term / k
            s += add
            if abs(add) < 1e-18 * abs(s):
                return s
            term *= x
            k += 1
            sign = -sign
    return x - math.log1p(x)


def _root(k):
    """x > 0 with x - log(1 + x) = -log(1 - k), 0 < k < 1."""
    L = -math.log1p(-k)
    x = math.sqrt(2 * L) if L < 1 else L + math.log1p(L) + 1
    for _ in range(100):
        f = _x_minus_log1p(x) - L
        nx = x - f * (1 + x) / x
        if nx <= 0:
            nx = x / 2
        if abs(nx - x) <= 1e-16 * x:
            return nx
        x = nx
    return x


def optimal_holding(alpha0, tau, cost):
    k = cost / (alpha0 * tau)
    if k >= 1:
        return None
    x = _root(k)
    return [tau * x, alpha0 * math.exp(-x)]


def _g(alpha0, rho, cost, h):
    return (alpha0 * -math.expm1(h * math.log(rho)) / (1 - rho) - cost) / h


def best_rebalance_period(alpha0, rho, cost):
    tau = -1 / math.log(rho)
    a = alpha0 / (1 - rho)
    if cost >= a:
        return None
    x = _root(cost / a)
    hs = sorted({max(1, math.floor(tau * x)), max(1, math.ceil(tau * x))})
    best = max(hs, key=lambda h: (_g(alpha0, rho, cost, h), -h))
    val = _g(alpha0, rho, cost, best)
    return None if val <= 0 else [best, val]
