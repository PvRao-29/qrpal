"""Static no-arbitrage checks on a chain of European options with one expiry.

Each check is "a portfolio with a non-negative payoff has a non-negative price":
    lower:        call >= forward (S e^{-qT} - K e^{-rT}) and call >= 0
    upper:        call <= S e^{-qT} (e^{-qT} shares dominate the call)
    spread:       C_i - C_{i+1} >= 0 (the bull spread pays >= 0)
    spread-bound: C_i - C_{i+1} <= (K_{i+1} - K_i) e^{-rT} (the bull spread pays <= K_{i+1} - K_i)
    butterfly:    slopes (C_i - C_{i-1}) / (K_i - K_{i-1}) are non-decreasing (a butterfly pays >= 0)
Convexity on adjacent triples implies it on every triple (slopes of chords of a piecewise-linear function), so
adjacent checks catch everything. Puts mirror calls: increasing in K with slope at most e^{-rT}, convex.

Time O(n), space O(n) for the output.
"""
import math

TOL = 1e-9


def _shape(strikes, prices, sign, disc):
    """Spread, spread-bound and butterfly checks; sign = +1 for calls (decreasing), -1 for puts (increasing)."""
    out = []
    for i in range(len(strikes) - 1):
        drop = sign * (prices[i] - prices[i + 1])               # what the right kind of spread costs
        if -drop > TOL:
            out.append(["spread", i])
        if drop - (strikes[i + 1] - strikes[i]) * disc > TOL:
            out.append(["spread-bound", i])
    for i in range(1, len(strikes) - 1):
        left = (prices[i] - prices[i - 1]) / (strikes[i] - strikes[i - 1])
        right = (prices[i + 1] - prices[i]) / (strikes[i + 1] - strikes[i])
        if left - right > TOL:
            out.append(["butterfly", i])
    return out


def call_violations(S, T, r, q, strikes, calls):
    fs, disc = S * math.exp(-q * T), math.exp(-r * T)
    out = []
    for i, (k, c) in enumerate(zip(strikes, calls)):
        if max(fs - k * disc, 0.0) - c > TOL:
            out.append(["lower", i])
        if c - fs > TOL:
            out.append(["upper", i])
    return out + _shape(strikes, calls, +1, disc)


def put_violations(S, T, r, q, strikes, puts):
    fs, disc = S * math.exp(-q * T), math.exp(-r * T)
    out = []
    for i, (k, p) in enumerate(zip(strikes, puts)):
        if max(k * disc - fs, 0.0) - p > TOL:
            out.append(["lower", i])
        if p - k * disc > TOL:
            out.append(["upper", i])
    return out + _shape(strikes, puts, -1, disc)
