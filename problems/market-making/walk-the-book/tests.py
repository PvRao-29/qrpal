import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}
FQ = {"tag": "Follow-up", "rtol": 1e-7, "atol": 1e-9}

ASKS = [[100.5, 200], [101, 300], [102, 500]]
BIDS = [[99.5, 100], [99, 400]]


def _book(rng):
    """A random one-sided book around a random mid: returns (levels, mid)."""
    side = rng.choice([1, -1])
    mid = round(rng.uniform(20, 200), 2)
    price = mid + side * 0.01 * rng.randint(1, 20)
    levels = []
    for _ in range(rng.randint(3, 8)):
        levels.append([round(price, 2), rng.randint(1, 60) * 10])
        price += side * 0.01 * rng.randint(1, 30)
    return levels, mid


def tests():
    rng = random.Random(74)
    t = [
        fn("Inside the first level", "fill", ASKS, 150, expected=[100.5, 150], **T),
        fn("Two levels", "fill", ASKS, 400, expected=[100.75, 400], **T),
        fn("The book runs out", "fill", ASKS, 1500, expected=[101.4, 1000], **T),
        fn("Selling into bids", "fill", BIDS, 300, expected=[29750 / 300, 300], **T),
        fn("Zero quantity", "fill", ASKS, 0, expected=[None, 0], **T),
        fn("Empty book", "fill", [], 100, expected=[None, 0], **T),
    ]
    for i in range(3):
        levels, _ = _book(rng)
        depth = sum(size for _, size in levels)
        qty = round(rng.uniform(0.05, 1.2) * depth, 1)
        t.append(fn(f"Random sweep #{i + 1}", "fill", levels, qty, hidden=True, **T))
    t += [
        fn("Slippage of a two-level buy", "slippage_bps", ASKS, 400, 100, expected=75.0, **F),
        fn("Slippage of a sell", "slippage_bps", BIDS, 300, 100, expected=250 / 3, **F),
        fn("Slippage when nothing fills", "slippage_bps", ASKS, 0, 100, expected=None, tag="Follow-up"),
    ]
    levels, mid = _book(rng)
    t.append(fn("Random slippage", "slippage_bps", levels, round(0.6 * sum(size for _, size in levels), 1), mid, hidden=True, **F))
    t += [
        fn("Largest size within 90 bp", "max_qty_within", ASKS, 90, 100, expected=6000 / 11, **FQ),
        fn("Limit tighter than the half-spread", "max_qty_within", ASKS, 40, 100, expected=0.0, **FQ),
        fn("Limit looser than the whole book", "max_qty_within", ASKS, 500, 100, expected=1000.0, **FQ),
        fn("Largest sell within 80 bp", "max_qty_within", BIDS, 80, 100, expected=250.0, **FQ),
    ]
    for i in range(3):
        levels, mid = _book(rng)
        first = abs(levels[0][0] - mid) / mid * 1e4
        last = abs(levels[-1][0] - mid) / mid * 1e4
        limit = round(first + rng.uniform(0.15, 0.85) * (last - first), 2)     # strictly between the best and worst level
        t.append(fn(f"Random size limit #{i + 1}", "max_qty_within", levels, limit, mid, hidden=True, **FQ))
    return t
