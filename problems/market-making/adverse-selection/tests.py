import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "rtol": 1e-9}


def tests():
    rng = random.Random(85)
    t = [
        fn("Even prior, 30% informed", "quotes", 90, 110, 0.5, 0.3, expected=[97.0, 103.0], **T),
        fn("No informed traders: no spread", "quotes", 90, 110, 0.3, 0.0, expected=[96.0, 96.0], **T),
        fn("Only informed traders: quotes at the extremes", "quotes", 90, 110, 0.3, 1.0, expected=[90.0, 110.0], **T),
        fn("Skewed prior: not symmetric about the mean", "quotes", 0, 1, 0.8, 0.5, expected=[4 / 7, 12 / 13], **T),
        fn("Value already known", "quotes", 50, 60, 1.0, 0.4, expected=[60.0, 60.0], **T),
        fn("Unlikely upside", "quotes", 20, 30, 0.1, 0.6, expected=[20 + 10 * 0.04 / 1.48, 20 + 10 * 0.16 / 0.52], **T),
    ]
    for i in range(4):
        lo = round(rng.uniform(0, 100), 2)
        t.append(fn(f"Random market #{i + 1}", "quotes", lo, round(lo + rng.uniform(1, 50), 2),
                    round(rng.uniform(0.05, 0.95), 3), round(rng.uniform(0.05, 0.95), 3), hidden=True, **T))
    t += [
        fn("No trades yet", "belief_after", 0.5, 0.3, "", expected=0.5, **F),
        fn("One buy", "belief_after", 0.5, 0.3, "B", expected=0.65, **F),
        fn("A buy and a sell cancel", "belief_after", 0.5, 0.3, "BS", expected=0.5, **F),
        fn("Three buys, one sell", "belief_after", 0.2, 0.4, "BBSB", expected=49 / 85, **F),
        fn("Same trades, different order", "belief_after", 0.2, 0.4, "SBBB", expected=49 / 85, **F),
        fn("Pure noise flow teaches nothing", "belief_after", 0.37, 0.0, "BBBBSB", expected=0.37, **F),
    ]
    for i in range(4):
        n = rng.randint(8, 40)
        p_buy = rng.choice([0.3, 0.5, 0.7])
        tape = "".join("B" if rng.random() < p_buy else "S" for _ in range(n))
        t.append(fn(f"Random tape #{i + 1}", "belief_after", round(rng.uniform(0.05, 0.95), 3), round(rng.uniform(0.05, 0.6), 3), tape, hidden=True, **F))
    return t
