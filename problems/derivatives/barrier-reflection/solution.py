"""Down-and-out and down-and-in calls by the reflection principle (continuous monitoring, no rebate).

Let X_t = ln(S_t/S) = nu t + sigma W_t, nu = r - q - sigma^2/2, b = ln(B/S) < 0. Reflection with a change of drift
gives the density of X_T on paths whose minimum stays above b:
    p(x) = phi_T(x - nu T) - e^{2 nu b / sigma^2} phi_T(x - 2b - nu T),   x > b,
(phi_T the N(0, sigma^2 T) density). Integrating (S e^x - K)^+ against it, with lambda = (r - q + sigma^2/2)/sigma^2:
 B <= K:  DOC = C_BS - [S e^{-qT} (B/S)^{2 lambda} N(y) - K e^{-rT} (B/S)^{2 lambda - 2} N(y - sigma sqrt T)],
          y = ln(B^2/(S K)) / (sigma sqrt T) + lambda sigma sqrt T;
 B > K:   DOC = S e^{-qT} N(x1) - K e^{-rT} N(x1 - s) - S e^{-qT} (B/S)^{2 lambda} N(y1) + K e^{-rT} (B/S)^{2 lambda - 2} N(y1 - s),
          x1 = ln(S/B)/s + lambda s, y1 = ln(B/S)/s + lambda s, s = sigma sqrt T.
In-out parity: DOC + DIC = vanilla. Hitting probability: P(min <= b) = N((b - nu T)/s) + e^{2 nu b/sigma^2} N((b + nu T)/s).

Time and space O(1).
"""
import math


def _N(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def _call(S, K, T, r, q, sigma):
    s = sigma * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q) * T) / s + 0.5 * s
    return S * math.exp(-q * T) * _N(d1) - K * math.exp(-r * T) * _N(d1 - s)


def down_and_out_call(S, K, B, T, r, q, sigma):
    if S <= B:
        return 0.0
    s = sigma * math.sqrt(T)
    lam = (r - q + 0.5 * sigma * sigma) / (sigma * sigma)
    fs, fk = S * math.exp(-q * T), K * math.exp(-r * T)
    h = B / S
    if B <= K:
        y = math.log(B * B / (S * K)) / s + lam * s
        di = fs * h ** (2 * lam) * _N(y) - fk * h ** (2 * lam - 2) * _N(y - s)
        return _call(S, K, T, r, q, sigma) - di
    x1 = math.log(S / B) / s + lam * s
    y1 = math.log(B / S) / s + lam * s
    return (fs * _N(x1) - fk * _N(x1 - s)
            - fs * h ** (2 * lam) * _N(y1) + fk * h ** (2 * lam - 2) * _N(y1 - s))


def down_and_in_call(S, K, B, T, r, q, sigma):
    return _call(S, K, T, r, q, sigma) - down_and_out_call(S, K, B, T, r, q, sigma)


def barrier_hit_prob(S, B, T, r, q, sigma):
    if S <= B:
        return 1.0
    s = sigma * math.sqrt(T)
    nu = r - q - 0.5 * sigma * sigma
    b = math.log(B / S)
    return _N((b - nu * T) / s) + math.exp(2 * nu * b / (sigma * sigma)) * _N((b + nu * T) / s)
