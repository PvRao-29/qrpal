import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-9}
LN2 = math.log(2)


def noisy(rng, n, sd=1.0):
    return [round(rng.gauss(0, sd), 3) for _ in range(n)]


def ticks(rng, n, mean_gap):
    """Strictly increasing timestamps with exponential gaps (rounded, minimum 0.001)."""
    t, out = 0.0, []
    for _ in range(n):
        out.append(round(t, 3))
        t += max(0.001, round(rng.expovariate(1 / mean_gap), 3))
    return out


def tests():
    rng = random.Random(43)
    t = [
        fn("Halfway each step", "ema", [1, 2, 3], 0.5, expected=[1.0, 1.5, 2.25], **T),
        fn("A shock decays geometrically", "ema", [10, 0, 0, 0], 0.5, expected=[10.0, 5.0, 2.5, 1.25], **T),
        fn("alpha = 1 copies the input", "ema", [3, -1, 4], 1.0, expected=[3.0, -1.0, 4.0], **T),
        fn("A constant stays constant", "ema", [2, 2, 2, 2], 0.3, expected=[2.0, 2.0, 2.0, 2.0], **T),
        fn("Empty input", "ema", [], 0.2, expected=[]),
        fn("Slow average of a noisy step", "ema", [0.2, -0.1, 0.3, 1.1, 0.8, 1.2, 0.9, 1.0], 0.2, **T),
        fn("Single observation", "ema", [7.5], 0.1, expected=[7.5], **T),
    ]
    for i in range(3):
        t.append(fn(f"Random series #{i + 1}", "ema", noisy(rng, rng.randint(30, 200), 2.0), round(rng.uniform(0.02, 0.6), 3), hidden=True, **T))
    t.append(fn("Trending series, small alpha", "ema", [round(0.05 * k + rng.gauss(0, 0.5), 3) for k in range(400)], 0.03, hidden=True, **T))

    t += [
        fn("Follow-up: half-life of one step", "alpha_from_half_life", 1, expected=0.5, **FU),
        fn("Follow-up: half-life of half a step", "alpha_from_half_life", 0.5, expected=0.75, **FU),
        fn("Follow-up: half-life of two steps", "alpha_from_half_life", 2, expected=1 - 1 / math.sqrt(2), **FU),
        fn("Follow-up: half-life of ten steps", "alpha_from_half_life", 10, **FU),
        fn("Follow-up: random half-life", "alpha_from_half_life", round(rng.uniform(3, 120), 2), hidden=True, **FU),
        fn("Follow-up: gaps of one half-life", "ema_irregular", [0, 8, 0], [0.0, LN2, 2 * LN2], 1.0, expected=[0.0, 4.0, 2.0], **FU),
        fn("Follow-up: a long gap nearly replaces the average", "ema_irregular", [0, 8, 0], [0.0, 3 * LN2, 5 * LN2], 1.0,
           expected=[0.0, 7.0, 1.75], **FU),
        fn("Follow-up: uneven gaps", "ema_irregular", [1, 2, 4, 3], [0, 1, 1.5, 4], 2.0, **FU),
        fn("Follow-up: no observations", "ema_irregular", [], [], 5.0, expected=[], tag="Follow-up"),
    ]
    for i, (gap, tau) in enumerate([(1.0, 2.0), (5.0, 1.5), (0.2, 3.0)]):
        n = rng.randint(30, 150)
        t.append(fn(f"Follow-up: random ticks #{i + 1}", "ema_irregular", noisy(rng, n, 2.0), ticks(rng, n, gap), tau, hidden=True, **FU))
    return t
