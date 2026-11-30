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
    rng = random.Random(9508)
    daily = ou_path(rng, 500, 8.0, 0.2, 0.6, 1 / 252, 0.0)
    coarse = ou_path(rng, 300, 2.0, -1.0, 1.5, 1.0, 1.0)          # kappa dt = 2: Euler is badly wrong here
    slow = ou_path(rng, 2000, 0.5, 3.0, 0.4, 1 / 252, 2.5)        # phi = 0.998
    tiny = ou_path(rng, 12, 1.0, 0.0, 1.0, 0.5, 0.8)
    zero_mean = ou_path(rng, 800, 20.0, 0.0, 2.0, 1 / 252, 0.1)
    return [
        fn("Worked example", "ou_mle", [1, 2, 2, 3], 1, expected=[3.0, L2, 2 / 3 * math.sqrt(L2)], **T),
        fn("Log-likelihood at the estimate, by hand", "ou_loglik", [1, 2, 2, 3], 1, 3.0, L2, 2 / 3 * math.sqrt(L2),
           expected=-1.5 * math.log(math.pi / 3) - 1.5, **T),
        fn("Explosive path", "ou_mle", [1, 2, 4, 8], 1, expected=None),
        fn("Oscillating path", "ou_mle", [1, -1, 1, -1, 1], 1, expected=None),
        fn("Exact geometric decay: zero noise", "ou_mle", [8, 4, 2, 1, 0.5], 1, expected=None),
        fn("Two points", "ou_mle", [1, 2], 1, expected=None),
        fn("A dozen points", "ou_mle", tiny, 0.5, **T),
        fn("A daily spread", "ou_mle", daily, 1 / 252, **T),
        fn("Log-likelihood of the daily spread at the truth", "ou_loglik", daily, 1 / 252, 0.2, 8.0, 0.6, **T),
        fn("Coarse sampling, kappa dt = 2, hidden", "ou_mle", coarse, 1.0, hidden=True, **T),
        fn("Slow reversion, phi near 1, hidden", "ou_mle", slow, 1 / 252, hidden=True, **T),
        fn("Log-likelihood, coarse sampling, hidden", "ou_loglik", coarse, 1.0, -1.0, 2.0, 1.5, hidden=True, **T),
        fn("Log-likelihood, a wrong speed, hidden", "ou_loglik", slow, 1 / 252, 3.0, 5.0, 0.4, hidden=True, **T),

        fn("Follow-up: known mean, by hand", "ou_mle_known_mean", [4, 2, 2, 1], 1, 0.0,
           expected=[math.log(12 / 7), math.sqrt(16 * math.log(12 / 7) / 19)], **FU, **T),
        fn("Follow-up: the worked example with its mean known", "ou_mle_known_mean", [1, 2, 2, 3], 1, 3.0,
           expected=[L2, 2 / 3 * math.sqrt(L2)], **FU, **T),
        fn("Follow-up: a path that moves away from the mean", "ou_mle_known_mean", [1, 2, 4], 1, 0.0, expected=None, **FU),
        fn("Follow-up: a zero-mean spread", "ou_mle_known_mean", zero_mean, 1 / 252, 0.0, **FU, **T),
        fn("Follow-up: coarse sampling, hidden", "ou_mle_known_mean", coarse, 1.0, -1.0, hidden=True, **FU, **T),
        fn("Follow-up: slow reversion, hidden", "ou_mle_known_mean", slow, 1 / 252, 3.0, hidden=True, **FU, **T),
    ]
