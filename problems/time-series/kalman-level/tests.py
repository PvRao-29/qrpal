import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-9}


def observe(rng, n, q, r, start=0.0):
    """A seeded path of the model: a random walk with step variance q seen through noise of variance r."""
    x, out = start, []
    for _ in range(n):
        x += rng.gauss(0, math.sqrt(q))
        out.append(round(x + rng.gauss(0, math.sqrt(r)), 3))
    return out


QUOTES = [10.2, 9.7, 10.4, 10.9, 10.1, 11.3, 11.0, 11.6]


def tests():
    rng = random.Random(48)
    a = observe(rng, 40, 0.5, 2.0)
    b = observe(rng, 120, 0.05, 1.0, start=20.0)
    c = observe(rng, 60, 3.0, 0.2)
    d = observe(rng, 2000, 0.2, 1.5, start=-5.0)
    return [
        fn("Two observations by hand", "filter_level", [3, 0], 1, 1, 0, 1, expected=[[2.0, 2 / 3], [0.75, 0.625]], **T),
        fn("A level that never moves", "filter_level", [3, 3, 3], 0, 1, 0, 1, expected=[[1.5, 0.5], [2.0, 1 / 3], [2.25, 0.25]], **T),
        fn("Certain prior, no drift: nothing to learn", "filter_level", [5, -2], 0, 1, 1.5, 0, expected=[[1.5, 0.0], [1.5, 0.0]], **T),
        fn("Certain prior, but the level moves", "filter_level", [4], 3, 1, 0, 0, expected=[[3.0, 0.75]], **T),
        fn("A few noisy quotes", "filter_level", QUOTES, 0.1, 0.4, 10.0, 1.0, **T),
        fn("No observations", "filter_level", [], 1, 1, 0, 1, expected=[]),
        fn("Random path, noisy observations", "filter_level", a, 0.5, 2.0, 0.0, 4.0, hidden=True, **T),
        fn("Random path, slow level", "filter_level", b, 0.05, 1.0, 18.0, 25.0, hidden=True, **T),
        fn("Random path, fast level", "filter_level", c, 3.0, 0.2, 1.0, 0.5, hidden=True, **T),
        fn("Static level, vague prior", "filter_level", observe(rng, 30, 0.0, 1.0, start=2.0), 0, 1.0, 0.0, 100.0, hidden=True, **T),
        fn("Long path", "filter_level", d, 0.2, 1.5, 0.0, 10.0, hidden=True, **T),

        fn("Follow-up: q is half of r", "steady_state_gain", 1, 2, expected=0.5, **FU),
        fn("Follow-up: q equals r", "steady_state_gain", 1, 1, expected=(math.sqrt(5) - 1) / 2, **FU),
        fn("Follow-up: q is twice r", "steady_state_gain", 2, 1, expected=math.sqrt(3) - 1, **FU),
        fn("Follow-up: a level that never moves", "steady_state_gain", 0, 1, expected=0.0, **FU),
        fn("Follow-up: only the ratio matters", "steady_state_gain", 0.5, 0.5, expected=(math.sqrt(5) - 1) / 2, **FU),
        fn("Follow-up: random gain, noisy regime", "steady_state_gain", round(rng.uniform(0.001, 0.05), 4), round(rng.uniform(0.5, 3), 3), hidden=True, **FU),
        fn("Follow-up: random gain, clean regime", "steady_state_gain", round(rng.uniform(2, 50), 3), round(rng.uniform(0.1, 1), 3), hidden=True, **FU),
        fn("Follow-up: random gain", "steady_state_gain", round(rng.uniform(0.1, 2), 3), round(rng.uniform(0.1, 2), 3), hidden=True, **FU),
        fn("Follow-up: likelihood of one observation", "log_likelihood", [3], 1, 1, 0, 1, expected=-0.5 * (math.log(6 * math.pi) + 3), **FU),
        fn("Follow-up: likelihood of nothing", "log_likelihood", [], 1, 1, 0, 1, expected=0.0, **FU),
        fn("Follow-up: likelihood of the quotes", "log_likelihood", QUOTES, 0.1, 0.4, 10.0, 1.0, **FU),
        fn("Follow-up: likelihood, random path", "log_likelihood", a, 0.5, 2.0, 0.0, 4.0, hidden=True, **FU),
        fn("Follow-up: likelihood, wrong parameters", "log_likelihood", c, 0.3, 1.0, 1.0, 0.5, hidden=True, **FU),
    ]
