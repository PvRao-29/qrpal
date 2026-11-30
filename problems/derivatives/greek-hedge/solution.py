"""Gamma-vega-delta neutral hedging under flat-vol Black-Scholes.

Greeks add across positions. The stock has delta 1 and no gamma or vega, so:
 1. choose n1, n2 hedging options with  n1 G1 + n2 G2 = -G_book,  n1 V1 + n2 V2 = -V_book  (Cramer's rule);
 2. then shares = -(D_book + n1 D1 + n2 D2).
Doing delta first is pointless: the options added in step 1 bring their own delta.
Under one flat vol, vega = gamma S^2 sigma T, so the matrix [[G1, G2], [V1, V2]] has determinant
G1 G2 S^2 sigma (T2 - T1): singular exactly when the two expiries are equal.
Follow-up: n = -G_book / G_h, shares = -(D_book + n D_h).

Time O(len(book)), space O(1).
"""
import math


def _greeks(S, K, T, r, q, sigma, kind):
    sd = sigma * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / sd
    d2 = d1 - sd
    N = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    eq, er = math.exp(-q * T), math.exp(-r * T)
    pdf = math.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi)
    if kind == "call":
        value, delta = S * eq * N(d1) - K * er * N(d2), eq * N(d1)
    else:
        value, delta = K * er * N(-d2) - S * eq * N(-d1), -eq * N(-d1)
    return {"value": value, "delta": delta, "gamma": eq * pdf / (S * sd), "vega": S * eq * pdf * math.sqrt(T)}


def book_greeks(S, r, q, sigma, book):
    tot = {"value": 0.0, "delta": 0.0, "gamma": 0.0, "vega": 0.0}
    for kind, K, T, qty in book:
        g = _greeks(S, K, T, r, q, sigma, kind)
        for k in tot:
            tot[k] += qty * g[k]
    return tot


def neutralize(S, r, q, sigma, book, hedge1, hedge2):
    b = book_greeks(S, r, q, sigma, book)
    h1 = _greeks(S, hedge1[1], hedge1[2], r, q, sigma, hedge1[0])
    h2 = _greeks(S, hedge2[1], hedge2[2], r, q, sigma, hedge2[0])
    a, c, e, f = h1["gamma"], h2["gamma"], h1["vega"], h2["vega"]
    det = a * f - c * e
    if abs(det) <= 1e-9 * (abs(a * f) + abs(c * e)):
        return None
    n1 = (-b["gamma"] * f + c * b["vega"]) / det
    n2 = (-a * b["vega"] + e * b["gamma"]) / det
    return [n1, n2, -(b["delta"] + n1 * h1["delta"] + n2 * h2["delta"])]


def gamma_hedge(S, r, q, sigma, book, hedge):
    b = book_greeks(S, r, q, sigma, book)
    h = _greeks(S, hedge[1], hedge[2], r, q, sigma, hedge[0])
    n = -b["gamma"] / h["gamma"]
    return [n, -(b["delta"] + n * h["delta"])]
