import math
import random
from engine.spec import fn

T = {"rtol": 1e-6}        # the follow-up needs a numerical root


def _flips(rng, n, p):
    return [1 if rng.random() < p else 0 for _ in range(n)]


def _wald_at_hypothesis(p0, p1, alpha, beta, under_h1):
    """Closed form when the truth is p0 or p1: the top is hit with probability alpha (or 1 - beta)."""
    a, b = math.log((1 - beta) / alpha), math.log(beta / (1 - alpha))
    p = p1 if under_h1 else p0
    top = 1 - beta if under_h1 else alpha
    drift = p * math.log(p1 / p0) + (1 - p) * math.log((1 - p1) / (1 - p0))
    return (top * a + (1 - top) * b) / drift


def _ruin(k, m, p):
    """Expected duration of a +-1 walk (up with probability p != 1/2) from 0 until it reaches +k or -m.
    For p1 = 1 - p0 with thresholds at whole numbers of steps, the SPRT is exactly this walk."""
    rho = (1 - p) / p
    top = (1 - rho ** m) / (1 - rho ** (m + k))
    return (k * top - m * (1 - top)) / (2 * p - 1)


def tests():
    rng = random.Random(8908)
    base = (0.5, 0.75, 0.05, 0.05)
    t = [
        fn("Eight heads in a row settle it", "sprt", [1] * 10, *base, expected=["H1", 8]),
        fn("Five tails in a row settle it", "sprt", [0] * 10, *base, expected=["H0", 5]),
        fn("Alternating flips drift down", "sprt", [1, 0] * 30, *base, expected=["H0", 22]),
        fn("Not enough flips yet", "sprt", [1, 1, 0], *base, expected=["continue", 3]),
        fn("No flips", "sprt", [], *base, expected=["continue", 0]),
        fn("Stop at the first crossing, whatever comes later", "sprt", [1] * 8 + [0] * 30, *base, expected=["H1", 8]),
        fn("Unequal error targets", "sprt", [0, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0], 0.5, 0.6, 0.01, 0.2,
           expected=["H0", 11]),
        fn("The thresholds are not 1 / alpha and beta", "sprt", [1, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1], 0.5, 0.7, 0.1, 0.4, expected=["H1", 8]),
    ]
    for name, p0, p1, alpha, beta, p_true, n in (("A true edge of 5%", 0.5, 0.55, 0.05, 0.05, 0.55, 3000),
                                                 ("No edge at all", 0.5, 0.55, 0.05, 0.05, 0.5, 3000)):
        t.append(fn(name, "sprt", _flips(rng, n, p_true), p0, p1, alpha, beta, hidden=True))
    # seed chosen so that the common mistakes (thresholds 1 / alpha and beta, or alpha and beta swapped) stop elsewhere
    t.append(fn("A rare event, unequal error targets", "sprt", _flips(random.Random(24), 600, 0.16), 0.1, 0.2, 0.05, 0.2, hidden=True))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: thresholds three steps away, truth at p0", "expected_sample_size", 1 / 3, 2 / 3, 1 / 9, 1 / 9, 1 / 3,
           expected=7.0, **F, **T),
        fn("Follow-up: a 50% coin against 60%, truth 50%", "expected_sample_size", 0.5, 0.6, 0.05, 0.05, 0.5,
           expected=_wald_at_hypothesis(0.5, 0.6, 0.05, 0.05, False), **F, **T),
        fn("Follow-up: a 50% coin against 60%, truth 60%", "expected_sample_size", 0.5, 0.6, 0.05, 0.05, 0.6,
           expected=_wald_at_hypothesis(0.5, 0.6, 0.05, 0.05, True), **F, **T),
        fn("Follow-up: truth in between", "expected_sample_size", 0.5, 0.6, 0.05, 0.05, 0.56, **F, **T),
        fn("Follow-up: a plain random walk in disguise", "expected_sample_size", 0.4, 0.6, 16 / 97, 16 / 97, 0.55,
           expected=_ruin(4, 4, 0.55), **F, **T),
        fn("Follow-up: zero drift", "expected_sample_size", 0.4, 0.6, 0.05, 0.05, 0.5, expected=None, **F),
    ]
    for i in range(3):
        p0 = round(rng.uniform(0.1, 0.7), 2)
        p1 = round(p0 + rng.uniform(0.05, 0.25), 2)
        alpha, beta = round(rng.uniform(0.01, 0.2), 3), round(rng.uniform(0.01, 0.2), 3)
        p_true = round(rng.uniform(max(0.05, p0 - 0.15), min(0.95, p1 + 0.15)), 3)
        t.append(fn(f"Follow-up: random design #{i + 1}", "expected_sample_size", p0, p1, alpha, beta, p_true, hidden=True, **F, **T))
    return t
