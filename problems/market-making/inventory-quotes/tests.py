import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-9}

HALF = (0.2 + 20 * math.log(16 / 15)) / 2          # half the spread in the statement's example


def _maker(rng):
    """Random (mid, q, gamma, sigma, time_left, k)."""
    return (round(rng.uniform(10, 300), 2), rng.randint(-20, 20), round(rng.uniform(0.01, 1.0), 3),
            round(rng.uniform(0.1, 3.0), 2), round(rng.uniform(0.05, 2.0), 2), round(rng.uniform(0.2, 8.0), 2))


def tests():
    rng = random.Random(4407)
    t = [
        fn("Long three units", "reservation_price", 100, 3, 0.1, 2, 0.5, expected=99.4, **T),
        fn("No time left: inventory no longer matters", "reservation_price", 50, 7, 0.2, 1.5, 0, expected=50.0, **T),
        fn("Spread in the example", "optimal_spread", 0.1, 2, 0.5, 1.5, expected=0.2 + 20 * math.log(16 / 15), **T),
        fn("Risk-neutral: the limit", "optimal_spread", 0, 2, 0.5, 1.5, expected=4 / 3, **T),
        fn("Almost risk-neutral: the logarithm needs care", "optimal_spread", 1e-08, 2, 0.5, 1.5,
           expected=2 / 1.5 + 1e-08 * (2 - 1 / 2.25) + 2e-16 / (3 * 3.375), **T),
        fn("Quotes when long", "quotes", 100, 3, 0.1, 2, 0.5, 1.5, expected=[99.4 - HALF, 99.4 + HALF], **T),
        fn("A risk-neutral maker does not skew", "quotes", 100, 5, 0, 2, 0.5, 4, expected=[99.75, 100.25], **T),
        fn("Skew when long", "skew_to_flatten", 3, 0.1, 2, 0.5, expected=-0.6, **T),
    ]
    m = _maker(rng)
    t.append(fn("Random reservation price", "reservation_price", *m[:5], hidden=True, **T))
    m = _maker(rng)
    t.append(fn("Random spread", "optimal_spread", m[2], m[3], m[4], m[5], hidden=True, **T))
    t.append(fn("Tiny gamma", "optimal_spread", 1e-12, 1.3, 0.75, 0.6, hidden=True, **T))
    t.append(fn("Random quotes", "quotes", *_maker(rng), hidden=True, **T))
    m = _maker(rng)
    t.append(fn("Random risk-neutral quotes", "quotes", m[0], m[1], 0, m[3], m[4], m[5], hidden=True, **T))
    m = _maker(rng)
    t.append(fn("Random skew", "skew_to_flatten", m[1], m[2], m[3], m[4], hidden=True, **T))
    t += [
        fn("Exponential fill rate", "best_distance_exponential", 0.8, expected=1.25, **F),
        fn("Power law, beta = 2", "best_distance_power", 1.0, 2.0, expected=1.0, **F),
        fn("Power law, beta = 3", "best_distance_power", 0.5, 3.0, expected=0.25, **F),
    ]
    t.append(fn("Random decay rate", "best_distance_exponential", round(rng.uniform(0.05, 20), 3), hidden=True, **F))
    for i in range(2):
        t.append(fn(f"Random power law #{i + 1}", "best_distance_power", round(rng.uniform(0.01, 5), 3), round(rng.uniform(1.1, 6), 3), hidden=True, **F))
    return t
