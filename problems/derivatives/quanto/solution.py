"""Quanto and composite options.

Under the foreign risk-neutral measure dS/S = (r_f - q) dt + sigma_s dW_s. The domestic measure uses the domestic
money account as numeraire; its density relative to the foreign one moves with X, which shifts every foreign
Brownian motion by its covariance with ln X: dW_s(foreign) = dW_s(domestic) + rho sigma_x dt. So under the domestic
measure dS/S = (r_f - q - rho sigma_s sigma_x) dt + sigma_s dW. Hence
    F_Q = S e^{(r_f - q - rho sigma_s sigma_x) T},  quanto call = e^{-r_d T} [F_Q N(d1) - K N(d2)]  (Black on F_Q).
Composite: Y = S X is the domestic price of a foreign share (a domestic asset with yield q), lognormal with vol
sqrt(sigma_s^2 + sigma_x^2 + 2 rho sigma_s sigma_x); the call on Y is Black-Scholes with rate r_d and yield q.

Time and space O(1).
"""
import math


def _N(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def quanto_forward(S, T, r_f, q, sigma_s, sigma_x, rho):
    return S * math.exp((r_f - q - rho * sigma_s * sigma_x) * T)


def quanto_call(S, K, T, r_d, r_f, q, sigma_s, sigma_x, rho):
    F = quanto_forward(S, T, r_f, q, sigma_s, sigma_x, rho)
    s = sigma_s * math.sqrt(T)
    d1 = math.log(F / K) / s + 0.5 * s
    return math.exp(-r_d * T) * (F * _N(d1) - K * _N(d1 - s))


def compo_call(S, X, K, T, r_d, r_f, q, sigma_s, sigma_x, rho):
    Y = S * X
    v = math.sqrt(sigma_s ** 2 + sigma_x ** 2 + 2 * rho * sigma_s * sigma_x)
    s = v * math.sqrt(T)
    d1 = (math.log(Y / K) + (r_d - q) * T) / s + 0.5 * s
    return Y * math.exp(-q * T) * _N(d1) - K * math.exp(-r_d * T) * _N(d1 - s)
