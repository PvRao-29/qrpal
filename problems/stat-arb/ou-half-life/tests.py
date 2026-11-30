import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
FU = {"tag": "Follow-up"}
L2 = math.log(2)


def ou_path(rng, n, kappa, mu, sigma, dt, x0):
    """An exact OU path sampled every dt, rounded to 4 decimals."""
    phi = math.exp(-kappa * dt)
    sd = sigma * math.sqrt((1 - phi * phi) / (2 * kappa))
    x, out = x0, []
    for _ in range(n):
        out.append(round(x, 4))
        x = mu + phi * (x - mu) + rng.gauss(0, sd)
    return out


def tests():
    rng = random.Random(9504)
    daily = ou_path(rng, 750, 12.0, 0.5, 0.8, 1 / 252, 0.3)
    slow = ou_path(rng, 3000, 0.15, 2.0, 0.3, 1 / 252, 2.4)
    fast = ou_path(rng, 400, 2.0, -1.0, 1.5, 0.1, 0.0)
    intraday = ou_path(rng, 5000, 40.0, 100.0, 4.0, 1 / (252 * 78), 100.2)
    return [
        fn("Worked example", "ou_from_ar1", [1, 2, 2, 3], 1, expected=[L2, 3.0, 1.0], **T),
        fn("Halving toward 10, half-day steps", "ou_from_ar1", [18, 14, 12, 11, 10.5], 0.5, expected=[2 * L2, 10.0, 0.5], **T),
        fn("Explosive series", "ou_from_ar1", [1, 2, 4, 8], 1, expected=None),
        fn("Oscillating series has no OU", "ou_from_ar1", [1, -1, 1, -1, 1], 1, expected=None),
        fn("Constant regressor", "ou_from_ar1", [4, 4, 4, 9], 1, expected=None),
        fn("Two points", "ou_from_ar1", [1, 2], 1, expected=None),
        fn("A daily spread, dt = 1/252", "ou_from_ar1", daily, 1 / 252, **T),
        fn("A fast series in tenths", "ou_from_ar1", fast, 0.1, **T),
        fn("A slow spread, phi near 1, hidden", "ou_from_ar1", slow, 1 / 252, hidden=True, **T),
        fn("Intraday bars, hidden", "ou_from_ar1", intraday, 1 / (252 * 78), hidden=True, **T),
        fn("A daily spread in days, hidden", "ou_from_ar1", daily, 1, hidden=True, **T),

        fn("Follow-up: worked example", "approx_half_life", [1, 2, 2, 3], 1, expected=2 * L2, **FU, **T),
        fn("Follow-up: halving toward 10", "approx_half_life", [18, 14, 12, 11, 10.5], 0.5, expected=L2, **FU, **T),
        fn("Follow-up: the shortcut 'works' on an oscillation", "approx_half_life", [1, -1, 1, -1, 1], 1, expected=L2 / 2, **FU, **T),
        fn("Follow-up: explosive", "approx_half_life", [1, 2, 4, 8], 1, expected=None, **FU),
        fn("Follow-up: a daily spread", "approx_half_life", daily, 1 / 252, **FU, **T),
        fn("Follow-up: slow spread, hidden", "approx_half_life", slow, 1 / 252, hidden=True, **FU, **T),
        fn("Follow-up: fast series, hidden", "approx_half_life", fast, 0.1, hidden=True, **FU, **T),
    ]
