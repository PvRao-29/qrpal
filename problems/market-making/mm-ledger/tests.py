import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-6}
F = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-6}

GAME = [["B", 86, 1], ["B", 91, 1], ["S", 85, 1], ["B", 93, 1], ["S", 84, 1]]
ROUND_TRIPS = [["B", 30, 1], ["S", 60, 1], ["B", 60, 1], ["S", 50, 1]]
SIZES = [["S", 99.5, 300], ["B", 100.5, 100], ["S", 99, 200]]


def _blotter(rng, n):
    return [[rng.choice("BS"), round(rng.uniform(90, 110), 2), rng.randint(1, 50)] for _ in range(n)]


def tests():
    rng = random.Random(52)
    t = [
        fn("Five trades, settles at 90", "settle", GAME, 90, expected=[-1, 101, 11], **T),
        fn("No trades", "settle", [], 50, expected=[0, 0, 0], **T),
        fn("One sale that goes wrong", "settle", [["B", 30, 1]], 56, expected=[-1, 30, -26], **T),
        fn("Flat book: the loss is locked in", "settle", ROUND_TRIPS, 56, expected=[0, -20, -20], **T),
        fn("Sizes and fractional prices", "settle", SIZES, 100.25, expected=[400, -39600.0, 500.0], **T),
    ]
    for i in range(4):
        t.append(fn(f"Random blotter #{i + 1}", "settle", _blotter(rng, rng.randint(6, 14)), round(rng.uniform(90, 110), 2), hidden=True, **T))
    t += [
        fn("Breakeven of the five-trade game", "breakeven", GAME, expected=101.0, **F),
        fn("Breakeven with no trades", "breakeven", [], expected=None, tag="Follow-up"),
        fn("Breakeven when flat", "breakeven", ROUND_TRIPS, expected=None, tag="Follow-up"),
        fn("Breakeven of a long position", "breakeven", SIZES, expected=99.0, **F),
        fn("Flat: quote is centred on theo", "skewed_quote", 100, 2, 0, 0.05, expected=[99.0, 101.0], **F),
        fn("Long: both quotes move down", "skewed_quote", 0.50, 0.10, 20, 0.001, expected=[0.43, 0.53], **F),
        fn("Short: both quotes move up", "skewed_quote", 88, 10, -1, 2, expected=[85.0, 95.0], **F),
    ]
    for i in range(2):
        t.append(fn(f"Random breakeven #{i + 1}", "breakeven", _blotter(rng, 2 * rng.randint(3, 6) + 1), hidden=True, **F))
    for i in range(2):
        t.append(fn(f"Random skew #{i + 1}", "skewed_quote", round(rng.uniform(20, 200), 2), round(rng.uniform(0.1, 5), 2),
                    rng.randint(-40, 40), round(rng.uniform(0.01, 0.2), 3), hidden=True, **F))
    return t
