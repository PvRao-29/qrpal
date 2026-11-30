"""Black-Scholes prices and Greeks, accurate in the tails.

Under the risk-neutral measure ln S_T ~ N(ln S + (r - q - sigma^2/2) T, sigma^2 T), and
    C = S e^{-qT} N(d1) - K e^{-rT} N(d2),   P = K e^{-rT} N(-d2) - S e^{-qT} N(-d1),
    d1 = (ln(S/K) + (r - q + sigma^2/2) T) / (sigma sqrt T),   d2 = d1 - sigma sqrt T.
N is computed as erfc(-x/sqrt 2)/2, never as 1 - N(-x), so a deep out-of-the-money price of 1e-100 keeps its
digits. Greeks use the identity S e^{-qT} n(d1) = K e^{-rT} n(d2):
    delta  call e^{-qT} N(d1), put -e^{-qT} N(-d1)
    gamma  e^{-qT} n(d1) / (S sigma sqrt T)                     (same for both)
    vega   S e^{-qT} n(d1) sqrt T                                (same for both; per 1.00 of vol)
    theta  dV/dt = -S e^{-qT} n(d1) sigma / (2 sqrt T) - r K e^{-rT} N(d2) + q S e^{-qT} N(d1)   (call)
                 = -S e^{-qT} n(d1) sigma / (2 sqrt T) + r K e^{-rT} N(-d2) - q S e^{-qT} N(-d1)   (put)
    rho    call K T e^{-rT} N(d2), put -K T e^{-rT} N(-d2)      (per 1.00 of rate)
Follow-up: vanna = d delta / d sigma = -e^{-qT} n(d1) d2 / sigma, volga = d vega / d sigma = vega d1 d2 / sigma.

Time and space O(1).
"""
import math

_SQRT2 = math.sqrt(2.0)
_INV_SQRT_2PI = 1.0 / math.sqrt(2.0 * math.pi)


def _N(x):
    return 0.5 * math.erfc(-x / _SQRT2)


def _n(x):
    return _INV_SQRT_2PI * math.exp(-0.5 * x * x)


def _d(S, K, T, r, q, sigma):
    sd = sigma * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / sd
    return d1, d1 - sd


def bs_price(S, K, T, r, q, sigma, kind):
    d1, d2 = _d(S, K, T, r, q, sigma)
    fs, fk = S * math.exp(-q * T), K * math.exp(-r * T)
    if kind == "call":
        return fs * _N(d1) - fk * _N(d2)
    return fk * _N(-d2) - fs * _N(-d1)


def bs_greeks(S, K, T, r, q, sigma, kind):
    d1, d2 = _d(S, K, T, r, q, sigma)
    eq, er, st = math.exp(-q * T), math.exp(-r * T), math.sqrt(T)
    pdf = _n(d1)
    gamma = eq * pdf / (S * sigma * st)
    vega = S * eq * pdf * st
    decay = -S * eq * pdf * sigma / (2 * st)
    if kind == "call":
        delta = eq * _N(d1)
        theta = decay - r * K * er * _N(d2) + q * S * eq * _N(d1)
        rho = K * T * er * _N(d2)
    else:
        delta = -eq * _N(-d1)
        theta = decay + r * K * er * _N(-d2) - q * S * eq * _N(-d1)
        rho = -K * T * er * _N(-d2)
    return {"delta": delta, "gamma": gamma, "vega": vega, "theta": theta, "rho": rho}


def bs_second_order(S, K, T, r, q, sigma):
    d1, d2 = _d(S, K, T, r, q, sigma)
    eq = math.exp(-q * T)
    vega = S * eq * _n(d1) * math.sqrt(T)
    return {"vanna": -eq * _n(d1) * d2 / sigma, "volga": vega * d1 * d2 / sigma}
