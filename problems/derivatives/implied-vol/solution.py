"""Robust Black-Scholes implied volatility (and the normal-model follow-up).

The BS price is strictly increasing in sigma from the lower no-arbitrage bound (sigma -> 0) to the upper bound
(sigma -> infinity), so a price strictly inside (lower, upper) has exactly one implied vol, and a price on or outside
the bounds has none:
    call: max(S e^{-qT} - K e^{-rT}, 0) < C < S e^{-qT};   put: max(K e^{-rT} - S e^{-qT}, 0) < P < K e^{-rT}.
In-the-money prices are converted to the out-of-the-money option by parity first (C - P = S e^{-qT} - K e^{-rT}):
the OTM price is all time value, so it is the well-conditioned quantity, and in the wings its BS price is computed
with erfc so a target of 1e-100 still has its digits. The root is bracketed in log sigma (the bracket is widened
until it contains the root) and found by bisection, which cannot fail on a monotone function; 200 halvings of
[ln 1e-4, ln 50] reach the last bit.
Bachelier: the call price (F - K) N(d) + s n(d) is increasing in s = sigma_n sqrt T with no upper bound; the same
bisection on s from the bound e^{-rT} max(F - K, 0).

Time O(iterations), space O(1).
"""
import math


def _N(x):
    return 0.5 * math.erfc(-x / math.sqrt(2.0))


def _otm_price(S, K, T, r, q, sigma, kind):
    sd = sigma * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / sd
    d2 = d1 - sd
    if kind == "call":
        return S * math.exp(-q * T) * _N(d1) - K * math.exp(-r * T) * _N(d2)
    return K * math.exp(-r * T) * _N(-d2) - S * math.exp(-q * T) * _N(-d1)


def _bisect(f, target, lo, hi):
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(math.exp(mid)) < target:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-15:
            break
    return math.exp(0.5 * (lo + hi))


def implied_vol(price, S, K, T, r, q, kind):
    fs, fk = S * math.exp(-q * T), K * math.exp(-r * T)
    if kind == "call":
        lower, upper = max(fs - fk, 0.0), fs
    else:
        lower, upper = max(fk - fs, 0.0), fk
    if not lower < price < upper:
        return None
    # price the out-of-the-money side (by parity), where the price is pure time value
    otm = "call" if K >= S * math.exp((r - q) * T) else "put"
    target = price if otm == kind else price - (fs - fk if kind == "call" else fk - fs)
    if target <= 0:
        return None
    f = lambda s: _otm_price(S, K, T, r, q, s, otm)
    lo, hi = math.log(1e-4), math.log(50.0)
    while f(math.exp(lo)) > target and lo > -40:
        lo -= 2
    return _bisect(f, target, lo, hi)


def _bachelier(F, K, s, kind):
    d = (F - K) / s
    n = math.exp(-0.5 * d * d) / math.sqrt(2 * math.pi)
    return (F - K) * _N(d) + s * n if kind == "call" else (K - F) * _N(-d) + s * n


def implied_normal_vol(price, F, K, T, r, kind):
    undisc = price * math.exp(r * T)
    lower = max(F - K, 0.0) if kind == "call" else max(K - F, 0.0)
    if not undisc > lower:
        return None
    otm = "call" if K >= F else "put"
    target = undisc if otm == kind else undisc - (F - K if kind == "call" else K - F)
    if target <= 0:
        return None
    f = lambda s: _bachelier(F, K, s, otm)
    lo, hi = math.log(1e-12 + abs(F - K) * 1e-3 + 1e-12), math.log(abs(F - K) + abs(F) + abs(K) + 1.0) + 3
    while f(math.exp(lo)) > target and lo > -700:
        lo -= 2
    while f(math.exp(hi)) < target:
        hi += 2
    return _bisect(f, target, lo, hi) / math.sqrt(T)
