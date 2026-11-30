"""Digitals and their call-spread replication under Black-Scholes.

Cash-or-nothing: e^{-rT} Q(S_T > K) = e^{-rT} N(d2). Asset-or-nothing: E[e^{-rT} S_T 1{S_T > K}] = S e^{-qT} N(d1)
(change to the stock numeraire). A call is asset digital minus K cash digitals.
The spread (C(K - eps) - C(K)) / eps pays min(max(S_T - K + eps, 0), eps) / eps >= 1{S_T > K}: it over-replicates
and tends to -dC/dK = e^{-rT} N(d2) as eps -> 0.
With a smile, C(K') = BS(K', sigma(K')), so -dC/dK = -dBS/dK - vega dsigma/dK = e^{-rT} N(d2) - vega * skew.

Time and space O(1).
"""
import math


def _N(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def _d(S, K, T, r, q, sigma):
    sd = sigma * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / sd
    return d1, d1 - sd


def _call(S, K, T, r, q, sigma):
    d1, d2 = _d(S, K, T, r, q, sigma)
    return S * math.exp(-q * T) * _N(d1) - K * math.exp(-r * T) * _N(d2)


def digital_prices(S, K, T, r, q, sigma):
    d1, d2 = _d(S, K, T, r, q, sigma)
    return [math.exp(-r * T) * _N(d2), S * math.exp(-q * T) * _N(d1)]


def call_spread_digital(S, K, T, r, q, sigma, eps):
    return (_call(S, K - eps, T, r, q, sigma) - _call(S, K, T, r, q, sigma)) / eps


def smile_digital(S, K, T, r, q, sigma, skew):
    d1, d2 = _d(S, K, T, r, q, sigma)
    vega = S * math.exp(-q * T) * math.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi) * math.sqrt(T)
    return math.exp(-r * T) * _N(d2) - vega * skew
