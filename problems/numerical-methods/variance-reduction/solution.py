"""Antithetic and control variates for E f(U), U ~ Uniform(0, 1).

Antithetic: average f over the pair (U, 1 - U). With Y = (f(U) + f(1 - U)) / 2,
    Var Y = (Var f + Cov(f(U), f(1 - U))) / 2,
and the variance reduction factor against plain Monte Carlo with the same number of evaluations (2 per pair) is
    VRF = Var f / (2 Var Y) = 1 / (1 + rho),   rho = Corr(f(U), f(1 - U)).
Monotone f gives rho < 0 (a gain); f symmetric about 1/2 gives rho = 1 (VRF = 1/2, a loss).

Control variate: Y - beta (U - 1/2) has the same mean; the best beta = Cov(f, U) / Var U leaves
    Var = Var f (1 - rho_fu^2),   VRF = 1 / (1 - rho_fu^2).
With a sample, beta is estimated by the regression slope, and the estimate is the fitted value at U = 1/2.

Exact moments. Polynomials: everything in exact fractions; E U^k = 1 / (k + 1), and f(1 - u) by expanding.
Working in fractions also avoids the cancellation in E f^2 - (E f)^2 when f has a large constant part.
Exponentials f = e^{au}: E f = (e^a - 1)/a, E f^2 = (e^{2a} - 1)/(2a), E f(U) f(1-U) = e^a,
E U f = e^a / a - (e^a - 1) / a^2.

Undefined cases return None: a constant f (Var f = 0) for both factors, an exactly linear f (perfect antithetic
or control: infinite VRF).

Time O(n) for the estimates, O(degree^2) for the exact factors.
"""
import math
from fractions import Fraction


def _f(kind, param):
    if kind == "exp":
        a = param
        return lambda u: math.exp(a * u)
    coeffs = param

    def f(u):
        v = 0.0
        for c in coeffs:
            v = v * u + c
        return v
    return f


def antithetic_estimate(kind: str, param, us: list) -> float:
    f = _f(kind, param)
    return sum((f(u) + f(1.0 - u)) / 2 for u in us) / len(us)


def control_variate_estimate(kind: str, param, us: list) -> float:
    f = _f(kind, param)
    ys = [f(u) for u in us]
    n = len(us)
    ubar, ybar = sum(us) / n, sum(ys) / n
    sxy = sum((u - ubar) * (y - ybar) for u, y in zip(us, ys))
    sxx = sum((u - ubar) ** 2 for u in us)
    return ybar - sxy / sxx * (ubar - 0.5)


# ---- exact moments -----------------------------------------------------------------------------------------
def _poly_mul(p, q):                     # coefficient lists, lowest degree first
    out = [Fraction(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return out


def _mean(p):                            # E p(U)
    return sum(c / (k + 1) for k, c in enumerate(p))


def _reflect(p):                         # coefficients of p(1 - u)
    out = [Fraction(0)] * len(p)
    for k, c in enumerate(p):
        for j in range(k + 1):
            out[j] += c * math.comb(k, j) * (-1) ** j
    return out


def _poly_moments(coeffs):
    p = [Fraction(c) for c in reversed(coeffs)]
    m = _mean(p)
    var = _mean(_poly_mul(p, p)) - m * m
    cov_anti = _mean(_poly_mul(p, _reflect(p))) - m * m
    cov_u = _mean(_poly_mul(p, [Fraction(0), Fraction(1)])) - m / 2
    return var, cov_anti, cov_u


def _exp_moments(a):
    ea = math.exp(a)
    m = math.expm1(a) / a
    var = math.expm1(2 * a) / (2 * a) - m * m
    cov_anti = ea - m * m
    cov_u = ea / a - math.expm1(a) / (a * a) - m / 2
    return var, cov_anti, cov_u


def _moments(kind, param):
    return _exp_moments(param) if kind == "exp" else _poly_moments(param)


def antithetic_vrf(kind: str, param) -> float:
    var, cov_anti, _ = _moments(kind, param)
    if var == 0 or var + cov_anti == 0:
        return None
    return float(var / (var + cov_anti))


def control_vrf(kind: str, param) -> float:
    var, _, cov_u = _moments(kind, param)
    if var == 0:
        return None
    rho2 = cov_u * cov_u * 12 / var
    if rho2 == 1:
        return None
    return float(1 / (1 - rho2))
