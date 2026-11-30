import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-15}
FU = {"tag": "Follow-up"}


def tests():
    rng = random.Random(9521)
    t = [
        fn("Both trade every step: no effect", "expected_overlap", 1.0, 1.0, 7, expected=7.0, **T),
        fn("Coin-flip trading, one step", "expected_overlap", 0.5, 0.5, 1, expected=1 / 3, **T),
        fn("One asset always trades", "expected_overlap", 1.0, 0.5, 2, expected=1.25, **T),
        fn("Correlation at one step, coin-flip trading", "epps_correlation", 0.8, 0.5, 0.5, 1, expected=0.8 / 3, **T),
        fn("A liquid and an illiquid stock, k = 1", "epps_correlation", 0.6, 0.2, 0.05, 1, expected=0.025, **T),
        fn("A liquid and an illiquid stock, k = 10", "epps_correlation", 0.6, 0.2, 0.05, 10, **T),
        fn("A liquid and an illiquid stock, k = 100", "epps_correlation", 0.6, 0.2, 0.05, 100, **T),
        fn("Very illiquid pair, long interval", "expected_overlap", 0.01, 0.02, 3000, **T),
        fn("Negative correlation shrinks toward zero too", "epps_correlation", -0.5, 0.3, 0.3, 4, **T),
    ]
    for i in range(4):
        pa, pb = round(rng.uniform(0.01, 1.0), 3), round(rng.uniform(0.01, 1.0), 3)
        t.append(fn(f"Epps curve, hidden #{i + 1}", "epps_correlation", round(rng.uniform(-0.9, 0.9), 3), pa, pb,
                    rng.choice([1, 3, 20, 400, 5000]), hidden=True, **T))
    t += [
        fn("Follow-up: liquid pair, 90%", "sampling_for", 0.5, 0.5, 0.9, **FU),
        fn("Follow-up: both trade every step", "sampling_for", 1.0, 1.0, 0.99, expected=1, **FU),
        fn("Follow-up: one step is enough for 33%", "sampling_for", 0.5, 0.5, 0.33, expected=1, **FU),
        fn("Follow-up: illiquid pair, 95%", "sampling_for", 0.01, 0.05, 0.95, **FU),
        fn("Follow-up: hidden #1", "sampling_for", 0.07, 0.3, 0.8, hidden=True, **FU),
        fn("Follow-up: hidden #2", "sampling_for", 0.02, 0.02, 0.99, hidden=True, **FU),
    ]
    return t
