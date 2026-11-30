import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
D = {"rtol": 1e-8, "atol": 1e-12}
P2 = {"tag": "Part 2"}
F = {"tag": "Follow-up"}


def _args(rng):
    S2 = round(rng.uniform(20, 300), 2)
    return [round(S2 * rng.uniform(0.6, 1.6), 2), S2, round(rng.uniform(0.05, 5), 3), round(rng.uniform(0, 0.05), 4),
            round(rng.uniform(0, 0.05), 4), round(rng.uniform(0.05, 0.6), 3), round(rng.uniform(0.05, 0.6), 3),
            round(rng.uniform(-0.9, 0.9), 3)]


def tests():
    rng = random.Random(1818)
    t = [
        # sigma^2 = 0.04 + 0.04 - 0.04: 20%; equal spots: the r = 0 ATM call on 100, 100 (2 Phi(0.1) - 1)
        fn("Equal assets, ratio vol 20%", "exchange_option", 100, 100, 1, 0, 0, 0.2, 0.2, 0.5,
           expected=100 * (2 * 0.539827837277029 - 1), **T),
        fn("Negative correlation, dividends", "exchange_option", 110, 100, 0.5, 0.02, 0.0, 0.3, 0.25, -0.3, **T),
        fn("Perfect correlation, same vol: intrinsic", "exchange_option", 100, 90, 1, 0, 0, 0.3, 0.3, 1.0,
           expected=10.0, **T),
        fn("Zero vol, dividends: forward intrinsic", "exchange_option", 100, 98, 2, 0.03, 0.01, 0.0, 0.0, 0.0,
           expected=max(100 * 2.718281828459045 ** -0.06 - 98 * 2.718281828459045 ** -0.02, 0.0), **T),
        fn("One riskless asset: a call on asset 1", "exchange_option", 100, 95, 1, 0.0, 0.0, 0.25, 0.0, 0.0, **T),
        fn("Perfect negative correlation", "exchange_option", 80, 100, 3, 0.01, 0.02, 0.3, 0.4, -1.0, **T),
        fn("Deep out of the money", "exchange_option", 30, 100, 0.25, 0.0, 0.0, 0.2, 0.1, 0.3, **T),
    ]
    for i in range(4):
        t.append(fn(f"Random exchange #{i + 1}", "exchange_option", *_args(rng), hidden=True, **T))
    t += [
        fn("Part 2: deltas, equal assets", "exchange_deltas", 100, 100, 1, 0, 0, 0.2, 0.2, 0.5,
           expected=[0.539827837277029, -0.460172162722971], **P2, **D),
        fn("Part 2: deltas with dividends", "exchange_deltas", 110, 100, 0.5, 0.02, 0.0, 0.3, 0.25, -0.3, **P2, **D),
        fn("Part 2: deltas, low correlation", "exchange_deltas", 60, 75, 2, 0.01, 0.03, 0.35, 0.2, 0.1, **P2, **D),
    ]
    for i in range(2):
        t.append(fn(f"Part 2: random deltas #{i + 1}", "exchange_deltas", *_args(rng), hidden=True, **P2, **D))
    t += [
        fn("Follow-up: best of two equal assets", "best_of_two", 100, 100, 1, 0, 0, 0.2, 0.2, 0.5,
           expected=100 + 100 * (2 * 0.539827837277029 - 1), **F, **T),
        fn("Follow-up: best of two with dividends", "best_of_two", 110, 100, 0.5, 0.02, 0.0, 0.3, 0.25, -0.3, **F, **T),
        fn("Follow-up: hidden", "best_of_two", *_args(rng), hidden=True, **F, **T),
    ]
    return t
