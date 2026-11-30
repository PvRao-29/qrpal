import random
from engine.spec import fn

F = {"tag": "Follow-up"}
FI = {"tag": "Follow-up", "rtol": 1e-9, "atol": 1e-12}

EXAMPLE = [["T", 100], ["T", 99], ["Q", 99, 101], ["T", 101], ["T", 99], ["T", 100], ["T", 100],
           ["Q", 100, 102], ["T", 100], ["Q", 99, 101], ["T", 100]]
SIZES = [300, 200, 500, 100, 400, 100, 300, 100]


def _with_sizes(events, sizes):
    it = iter(sizes)
    return [e + [next(it)] if e[0] == "T" else e for e in events]


def _textbook(events):
    """The other common convention (a zero tick takes the direction of the last non-zero price change).
    Only used to pick random tapes on which the two conventions disagree."""
    twice_mid, last_price, last_dir, out = None, None, "B", []
    for e in events:
        if e[0] == "Q":
            twice_mid = e[1] + e[2]
            continue
        p = e[1]
        if last_price is not None and p != last_price:
            last_dir = "B" if p > last_price else "S"
        out.append(("B" if 2 * p > twice_mid else "S") if twice_mid is not None and 2 * p != twice_mid else last_dir)
        last_price = p
    return out


def _stated(events):
    twice_mid, last_price, last, out = None, None, "B", []
    for e in events:
        if e[0] == "Q":
            twice_mid = e[1] + e[2]
            continue
        p = e[1]
        if twice_mid is not None and 2 * p != twice_mid:
            last = "B" if 2 * p > twice_mid else "S"
        elif last_price is not None and p != last_price:
            last = "B" if p > last_price else "S"
        out.append(last)
        last_price = p
    return out


def _tape(rng, n, sizes=False):
    """A random tape on an integer tick grid: quotes that wander, trades at the bid, the ask, the mid, the
    previous trade price, or anywhere near the quotes. Some tapes start with trades before the first quote."""
    bid, spread = rng.randint(90, 110), rng.choice([1, 2, 2, 4])
    events, last = [], None
    if rng.random() < 0.5:
        events.append(["Q", bid, bid + spread])
    for _ in range(n):
        if rng.random() < 0.35:
            bid += rng.choice([-1, 0, 0, 1])
            spread = rng.choice([1, 2, 2, 4])
            events.append(["Q", bid, bid + spread])
            continue
        r = rng.random()
        if r < 0.3:
            price = bid
        elif r < 0.55:
            price = bid + spread
        elif r < 0.8 and spread % 2 == 0:
            price = bid + spread // 2
        elif r < 0.93 and last is not None:
            price = last
        else:
            price = bid + rng.randint(-1, spread + 1)
        last = price
        events.append(["T", price] + ([rng.randint(1, 20) * 100] if sizes else []))
    return events


def _distinguishing_tape(rng, n, sizes=False):
    """A random tape on which the stated zero-tick rule and the textbook one give different labels."""
    while True:
        ev = _tape(rng, n, sizes)
        if _stated(ev) != _textbook(ev):
            return ev


def tests():
    rng = random.Random(2024)
    t = [
        fn("The tape from the statement", "classify", EXAMPLE, expected=["B", "S", "B", "S", "B", "B", "S", "S"]),
        fn("At and through the quotes", "classify", [["Q", 100, 102], ["T", 102], ["T", 100], ["T", 104], ["T", 99]],
           expected=["B", "S", "B", "S"]),
        fn("No quotes at all: the tick rule alone", "classify", [["T", 10], ["T", 11], ["T", 11], ["T", 10], ["T", 10], ["T", 12]],
           expected=["B", "B", "B", "S", "S", "B"]),
        fn("First trade exactly at the mid", "classify", [["Q", 99, 101], ["T", 100]], expected=["B"]),
        fn("A zero tick copies a label that came from the quote rule", "classify",
           [["T", 100], ["Q", 101, 103], ["T", 101], ["Q", 100, 102], ["T", 101]], expected=["B", "S", "S"]),
        fn("Odd spread: the mid is between ticks, so the quote rule always decides", "classify",
           [["Q", 100, 101], ["T", 100], ["T", 101], ["T", 101], ["T", 100]], expected=["S", "B", "B", "S"]),
        fn("Trades before the first quote still set the tick", "classify",
           [["T", 50], ["T", 49], ["T", 49], ["Q", 48, 50], ["T", 49]], expected=["B", "S", "S", "S"]),
        fn("Empty tape", "classify", [], expected=[]),
    ]
    for i, n in enumerate([40, 80, 150, 300]):
        t.append(fn(f"Random tape #{i + 1}", "classify", _distinguishing_tape(rng, n), hidden=True))
    t.append(fn("Long random tape", "classify", _tape(rng, 3000), hidden=True))
    t += [
        fn("Signed volume of the statement tape", "signed_volume", _with_sizes(EXAMPLE, SIZES), expected=600, **F),
        fn("Imbalance of the statement tape", "flow_imbalance", _with_sizes(EXAMPLE, SIZES), expected=0.3, **FI),
        fn("Only buys", "flow_imbalance", [["Q", 10, 12], ["T", 12, 500], ["T", 12, 700]], expected=1.0, **FI),
        fn("Nothing traded: signed volume", "signed_volume", [["Q", 10, 12]], expected=0, **F),
        fn("Nothing traded: imbalance is undefined", "flow_imbalance", [["Q", 10, 12]], expected=None, **F),
    ]
    for i, n in enumerate([60, 200]):
        t.append(fn(f"Random signed volume #{i + 1}", "signed_volume", _distinguishing_tape(rng, n, sizes=True), hidden=True, **F))
    for i, n in enumerate([60, 200]):
        t.append(fn(f"Random imbalance #{i + 1}", "flow_imbalance", _distinguishing_tape(rng, n, sizes=True), hidden=True, **FI))
    return t
