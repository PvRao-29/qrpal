import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(41)
    t = [
        fn("Heavy bid pulls fair value up", "weighted_mid", 100, 300, 101, 100, expected=100.75, **T),
        fn("Equal sizes give the plain mid", "weighted_mid", 100, 250, 101, 250, expected=100.5, **T),
        fn("Heavy ask, five-cent market", "weighted_mid", 19.98, 300, 20.03, 1200, expected=19.99, **T),
        fn("Nothing bid: fair value is the bid", "weighted_mid", 99.5, 0, 100, 40, expected=99.5, **T),
        fn("Nothing offered: fair value is the ask", "weighted_mid", 99.5, 40, 100, 0, expected=100.0, **T),
        fn("No size on either side", "weighted_mid", 10, 0, 11, 0, expected=None),
    ]
    for i in range(4):
        bid = round(rng.uniform(5, 500), 2)
        ask = round(bid + 0.01 * rng.randint(1, 8), 2)
        t.append(fn(f"Random book #{i + 1}", "weighted_mid", bid, rng.randint(1, 5000), ask, rng.randint(1, 5000), hidden=True, **T))
    t += [
        fn("Imbalance: three to one on the bid", "imbalance", 300, 100, expected=0.5, **F),
        fn("Imbalance: nothing bid", "imbalance", 0, 50, expected=-1.0, **F),
        fn("Imbalance: empty book", "imbalance", 0, 0, expected=None, tag="Follow-up"),
        fn("Microprice from the imbalance", "mid_from_imbalance", 100, 101, 0.5, expected=100.75, **F),
        fn("Zero imbalance is the mid", "mid_from_imbalance", 100, 101, 0, expected=100.5, **F),
        fn("Imbalance of -1 is the bid", "mid_from_imbalance", 100, 101, -1, expected=100.0, **F),
    ]
    for i in range(2):
        t.append(fn(f"Random imbalance #{i + 1}", "imbalance", rng.randint(1, 5000), rng.randint(1, 5000), hidden=True, **F))
    for i in range(2):
        bid = round(rng.uniform(5, 500), 2)
        ask = round(bid + 0.01 * rng.randint(1, 8), 2)
        t.append(fn(f"Random microprice from imbalance #{i + 1}", "mid_from_imbalance", bid, ask, round(rng.uniform(-1, 1), 4), hidden=True, **F))
    return t
