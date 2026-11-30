"""Black-76 and the Bachelier (normal) model.

A futures position costs nothing, so E_Q[dF] = 0: F_T is lognormal with mean F. Then
    V = e^{-rT} E[(F_T - K)^+] = e^{-rT} (F N(d1) - K N(d2)),   d1,2 = (ln(F/K) +- sigma^2 T / 2) / (sigma sqrt T),
the put by parity (C - P = e^{-rT}(F - K)). Black-Scholes with q = r and S = F gives the same numbers.
Greeks in F: delta = e^{-rT} N(d1) (call), -e^{-rT} N(-d1) (put); gamma = e^{-rT} n(d1) / (F sigma sqrt T);
vega = e^{-rT} F n(d1) sqrt T.
Bachelier: F_T = F + s Z with s = sigma_n sqrt T, so E[(F_T - K)^+] = (F - K) N(d) + s n(d), d = (F - K) / s; the
put is (K - F) N(-d) + s n(d).

Time and space O(1).
"""
import math


def _N(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def _n(x):
    return math.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)


def _d(F, K, T, sigma):
    sd = sigma * math.sqrt(T)
    d1 = (math.log(F / K) + 0.5 * sd * sd) / sd
    return d1, d1 - sd


def black76(F, K, T, r, sigma, kind):
    d1, d2 = _d(F, K, T, sigma)
    df = math.exp(-r * T)
    if kind == "call":
        return df * (F * _N(d1) - K * _N(d2))
    return df * (K * _N(-d2) - F * _N(-d1))


def black76_greeks(F, K, T, r, sigma, kind):
    d1, d2 = _d(F, K, T, sigma)
    df = math.exp(-r * T)
    delta = df * _N(d1) if kind == "call" else -df * _N(-d1)
    return {"delta": delta, "gamma": df * _n(d1) / (F * sigma * math.sqrt(T)), "vega": df * F * _n(d1) * math.sqrt(T)}


def bachelier(F, K, T, r, sigma_n, kind):
    s = sigma_n * math.sqrt(T)
    d = (F - K) / s
    df = math.exp(-r * T)
    if kind == "call":
        return df * ((F - K) * _N(d) + s * _n(d))
    return df * ((K - F) * _N(-d) + s * _n(d))
