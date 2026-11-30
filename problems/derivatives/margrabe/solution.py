"""Margrabe's exchange option: the right to swap asset 2 for asset 1 at T, payoff (S1_T - S2_T)^+.

Use asset 2 as numeraire: under its measure the ratio X = S1/S2 (adjusted for the yields) is a driftless lognormal
with vol sigma^2 = sigma1^2 + sigma2^2 - 2 rho sigma1 sigma2, and V/S2 = e^{-q2 T} E^2[(X_T - 1)^+]. So
    V = S1 e^{-q1 T} N(d1) - S2 e^{-q2 T} N(d2),  d1 = (ln(S1/S2) + (q2 - q1 + sigma^2/2) T)/(sigma sqrt T), d2 = d1 - sigma sqrt T:
Black-Scholes with S2 e^{-q2 T} as the "strike" and no interest rate anywhere. If sigma = 0 the ratio is
deterministic and V = max(S1 e^{-q1 T} - S2 e^{-q2 T}, 0). V is homogeneous of degree one, so
V = S1 dV/dS1 + S2 dV/dS2 with dV/dS1 = e^{-q1 T} N(d1), dV/dS2 = -e^{-q2 T} N(d2).
Follow-up: max(S1, S2) = S2 + (S1 - S2)^+.

Time and space O(1).
"""
import math


def _N(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def _vol2(sigma1, sigma2, rho):
    v = sigma1 * sigma1 + sigma2 * sigma2 - 2 * rho * sigma1 * sigma2
    return 0.0 if v <= 1e-14 else v


def exchange_option(S1, S2, T, q1, q2, sigma1, sigma2, rho):
    f1, f2 = S1 * math.exp(-q1 * T), S2 * math.exp(-q2 * T)
    v2 = _vol2(sigma1, sigma2, rho)
    if v2 == 0.0:
        return max(f1 - f2, 0.0)
    s = math.sqrt(v2 * T)
    d1 = math.log(f1 / f2) / s + 0.5 * s
    return f1 * _N(d1) - f2 * _N(d1 - s)


def exchange_deltas(S1, S2, T, q1, q2, sigma1, sigma2, rho):
    f1, f2 = S1 * math.exp(-q1 * T), S2 * math.exp(-q2 * T)
    v2 = _vol2(sigma1, sigma2, rho)
    s = math.sqrt(v2 * T)
    d1 = math.log(f1 / f2) / s + 0.5 * s
    return [math.exp(-q1 * T) * _N(d1), -math.exp(-q2 * T) * _N(d1 - s)]


def best_of_two(S1, S2, T, q1, q2, sigma1, sigma2, rho):
    return S2 * math.exp(-q2 * T) + exchange_option(S1, S2, T, q1, q2, sigma1, sigma2, rho)
