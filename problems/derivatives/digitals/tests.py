import random
from engine.spec import fn

T = {"rtol": 1e-8, "atol": 1e-14}
F = {"tag": "Follow-up"}
P2 = {"tag": "Part 2"}


def tests():
    rng = random.Random(606)
    t = [
        # Phi(-0.1) and 100 Phi(0.1)
        fn("At the money, zero rates", "digital_prices", 100, 100, 1, 0, 0, 0.2,
           expected=[0.460172162722971, 53.9827837277029], **T),
        fn("With rates and dividends", "digital_prices", 50, 45, 0.5, 0.04, 0.02, 0.3, **T),
        fn("Far out of the money", "digital_prices", 100, 300, 0.25, 0.03, 0, 0.2, **T),
        fn("Deep in the money: close to a bond", "digital_prices", 100, 30, 1, 0.05, 0.01, 0.2, **T),
        fn("A day to expiry", "digital_prices", 100, 100.5, 1 / 365, 0.02, 0, 0.3, **T),
    ]
    for i in range(3):
        S = round(rng.uniform(20, 200), 2)
        t.append(fn(f"Random digitals #{i + 1}", "digital_prices", S, round(S * rng.uniform(0.5, 2), 2),
                    round(rng.uniform(0.01, 5), 3), round(rng.uniform(-0.01, 0.08), 4), round(rng.uniform(0, 0.04), 4),
                    round(rng.uniform(0.08, 0.7), 3), hidden=True, **T))
    t += [
        fn("Part 2: a wide spread", "call_spread_digital", 100, 100, 1, 0, 0, 0.2, 1.0, **P2, **T),
        fn("Part 2: tight spread, close to the digital", "call_spread_digital", 100, 100, 1, 0, 0, 0.2, 0.01,
           expected=0.460172162722971, rtol=5e-4, **P2),
        fn("Part 2: tighter", "call_spread_digital", 100, 100, 1, 0, 0, 0.2, 0.01, **P2, **T),
        fn("Part 2: out of the money, with carry", "call_spread_digital", 80, 100, 0.5, 0.05, 0.01, 0.35, 0.5, **P2, **T),
        fn("Part 2: in the money", "call_spread_digital", 120, 100, 2, 0.03, 0.0, 0.25, 2.0, **P2, **T),
    ]
    for i in range(3):
        S = round(rng.uniform(20, 200), 2)
        K = round(S * rng.uniform(0.6, 1.6), 2)
        t.append(fn(f"Part 2: random spread #{i + 1}", "call_spread_digital", S, K, round(rng.uniform(0.05, 3), 3),
                    round(rng.uniform(0, 0.08), 4), round(rng.uniform(0, 0.04), 4), round(rng.uniform(0.1, 0.6), 3),
                    round(K * rng.uniform(0.001, 0.05), 4), hidden=True, **P2, **T))
    t += [
        fn("Follow-up: no skew is the flat digital", "smile_digital", 100, 100, 1, 0, 0, 0.2, 0.0,
           expected=0.460172162722971, **F, **T),
        fn("Follow-up: equity skew raises the digital", "smile_digital", 100, 100, 1, 0, 0, 0.2, -0.002, **F, **T),
        fn("Follow-up: upside skew", "smile_digital", 100, 110, 0.5, 0.03, 0.01, 0.25, 0.001, **F, **T),
    ]
    for i in range(2):
        S = round(rng.uniform(50, 150), 2)
        t.append(fn(f"Follow-up: random smile #{i + 1}", "smile_digital", S, round(S * rng.uniform(0.8, 1.25), 2),
                    round(rng.uniform(0.1, 2), 3), round(rng.uniform(0, 0.06), 4), round(rng.uniform(0, 0.03), 4),
                    round(rng.uniform(0.15, 0.4), 3), round(rng.uniform(-0.004, 0.002), 5), hidden=True, **F, **T))
    return t
