import math
import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def _gamma(prices):
    d = [b - a for a, b in zip(prices, prices[1:])]
    return sum(x * y for x, y in zip(d[1:], d[:-1])) / (len(prices) - 2)


def _tape(rng, n, spread_ticks, drift_ticks, vol_ticks):
    """Trade prices on a one-cent grid: a drifting random-walk mid plus bounce of +/- spread/2."""
    mid = rng.randint(2000, 20000)                       # in cents
    prices = []
    for _ in range(n):
        mid += drift_ticks + rng.choice([-vol_ticks, 0, vol_ticks])
        side = rng.choice([1, -1])
        prices.append(round((mid + side * spread_ticks / 2) / 100, 3))
    return prices


def tests():
    rng = random.Random(118)
    t = [
        fn("Spread of 1", "bounce_autocov", 1.0, expected=-0.25, **T),
        fn("A two-cent spread", "bounce_autocov", 0.02, expected=-0.0001, **T),
        fn("No spread, no bounce", "bounce_autocov", 0.0, expected=0.0, **T),
        fn("Seven trades", "roll_spread", [100.5, 100.5, 99.5, 100.5, 99.5, 99.5, 100.5], expected=2 * math.sqrt(0.4), **T),
        fn("Perfect alternation reads as twice the spread", "roll_spread", [100.5, 99.5, 100.5, 99.5], expected=2.0, **T),
        fn("A trend has positive autocovariance", "roll_spread", [1, 2, 3, 4], expected=None),
        fn("Zero autocovariance", "roll_spread", [1, 2, 2], expected=None),
        fn("Too few prices", "roll_spread", [100.5, 99.5], expected=None),
        fn("Random spread", "bounce_autocov", round(rng.uniform(0.01, 5), 3), hidden=True, **T),
    ]
    made = 0
    while made < 4:                                       # drifting tapes with a clearly negative autocovariance
        prices = _tape(rng, rng.randint(60, 200), rng.choice([2, 4, 6, 10]), rng.choice([1, 2, 3]), rng.choice([0, 1, 2]))
        if _gamma(prices) < -1e-6:
            made += 1
            t.append(fn(f"Random tape #{made}", "roll_spread", prices, hidden=True, **T))
    t += [
        fn("Pure bounce", "change_autocorr", 2.0, 0.0, expected=-0.5, **F),
        fn("Bounce plus a moving mid", "change_autocorr", 2.0, 1.0, expected=-1 / 3, **F),
        fn("No spread: a random walk", "change_autocorr", 0.0, 1.0, expected=0.0, **F),
        fn("Nothing moves: undefined", "change_autocorr", 0.0, 0.0, expected=None, tag="Follow-up"),
    ]
    for i in range(3):
        t.append(fn(f"Random spread and volatility #{i + 1}", "change_autocorr", round(rng.uniform(0.01, 2), 3), round(rng.uniform(0.01, 2), 3), hidden=True, **F))
    return t
