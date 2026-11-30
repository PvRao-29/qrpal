import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
FU = {"tag": "Follow-up"}

X = [1, 2, 3, 4, 5]
Y = [7, 11, 12, 11, 9]
Y2 = [9, 9, 11, 11, 10]


def pair(rng, n, b, noise_y, noise_x, x0=50.0):
    """Prices: a latent random walk z; x = z + noise, y = 3 + b z + noise. Rounded to cents."""
    z, xs, ys = x0, [], []
    for _ in range(n):
        z += rng.gauss(0, 0.5)
        xs.append(round(z + rng.gauss(0, noise_x), 2))
        ys.append(round(3 + b * z + rng.gauss(0, noise_y), 2))
    return ys, xs


def tests():
    rng = random.Random(9502)
    p1 = pair(rng, 250, 1.3, 0.8, 0.3)
    p2 = pair(rng, 500, 0.6, 0.2, 1.0, x0=80.0)
    p3 = pair(rng, 1000, 2.5, 3.0, 0.5, x0=30.0)
    # nearly uncorrelated series on very different scales: the textbook TLS formula cancels here
    wx = [round(100 + rng.gauss(0, 10), 2) for _ in range(400)]
    wy = [round(rng.gauss(0, 0.01) + 1e-5 * (u - 100), 6) for u in wx]
    return [
        fn("Worked example: OLS", "ols_hedge", Y, X, expected=0.4, **T),
        fn("Worked example: reversed OLS", "reverse_hedge", Y, X, expected=4.0, **T),
        fn("Worked example: total least squares", "tls_hedge", Y, X, expected=2.0, **T),
        fn("Equal variances, strong correlation", "tls_hedge", [2, 1, 4, 3, 5], X, expected=1.0, **T),
        fn("A second small case", "tls_hedge", Y2, X, expected=0.5, **T),
        fn("A perfect line: every method agrees", "tls_hedge", [1, -1, -3, -5, -7], X, expected=-2.0, **T),
        fn("A perfect line: OLS", "ols_hedge", [1, -1, -3, -5, -7], X, expected=-2.0, **T),
        fn("Swapping the legs inverts TLS", "tls_hedge", X, Y, expected=0.5, **T),
        fn("Uncorrelated, x wider: horizontal", "tls_hedge", [0, 1, 0, -1], [-2, 0, 2, 0], expected=0.0, **T),
        fn("Uncorrelated, y wider: vertical", "tls_hedge", [-2, 0, 2, 0], [0, 1, 0, -1], expected=None),
        fn("Uncorrelated, equal spread: no direction", "tls_hedge", [0, 1, 0, -1], [-1, 0, 1, 0], expected=None),
        fn("Uncorrelated: reversed OLS undefined", "reverse_hedge", [0, 1, 0, -1], [-2, 0, 2, 0], expected=None),
        fn("Partner never moves", "ols_hedge", [3, 4, 5], [7, 7, 7], expected=None),
        fn("Partner never moves: TLS is vertical", "tls_hedge", [3, 4, 5], [7, 7, 7], expected=None),
        fn("Traded leg never moves: TLS is flat", "tls_hedge", [7, 7, 7], [3, 4, 5], expected=0.0, **T),
        fn("One point", "tls_hedge", [3], [4], expected=None),
        fn("Cointegrated pair: OLS", "ols_hedge", *p1, **T),
        fn("Cointegrated pair: TLS", "tls_hedge", *p1, **T),
        fn("Noisy partner: OLS, hidden", "ols_hedge", *p2, hidden=True, **T),
        fn("Noisy partner: TLS, hidden", "tls_hedge", *p2, hidden=True, **T),
        fn("Noisy partner: reversed OLS, hidden", "reverse_hedge", *p2, hidden=True, **T),
        fn("Long history: TLS, hidden", "tls_hedge", *p3, hidden=True, **T),
        fn("Prices in cents: TLS is not unit-free, hidden", "tls_hedge", [100 * v for v in p1[0]], p1[1], hidden=True, **T),
        fn("Nearly uncorrelated, very different scales, hidden", "tls_hedge", wy, wx, hidden=True, **T),

        fn("Follow-up: worked example", "rma_hedge", Y, X, expected=math.sqrt(1.6), **FU, **T),
        fn("Follow-up: perfect line", "rma_hedge", [1, -1, -3, -5, -7], X, expected=-2.0, **FU, **T),
        fn("Follow-up: uncorrelated", "rma_hedge", [0, 1, 0, -1], [-2, 0, 2, 0], expected=None, **FU),
        fn("Follow-up: cointegrated pair", "rma_hedge", *p1, **FU, **T),
        fn("Follow-up: noisy partner, hidden", "rma_hedge", *p2, hidden=True, **FU, **T),
        fn("Follow-up: prices in cents, hidden", "rma_hedge", [100 * v for v in p1[0]], p1[1], hidden=True, **FU, **T),
    ]
