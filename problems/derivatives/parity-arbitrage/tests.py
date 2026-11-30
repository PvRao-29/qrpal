import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
P2 = {"tag": "Part 2"}


def _quotes(rng, S, K, Tm, r, q, mis, spread):
    """Call and put quotes around parity: the call carries a mispricing `mis`, each spread is `spread` wide."""
    put_mid = round(rng.uniform(1, 10), 4)
    call_mid = put_mid + S * math.exp(-q * Tm) - K * math.exp(-r * Tm) + mis
    call_mid = max(call_mid, spread)
    return [round(call_mid - spread / 2, 6), round(call_mid + spread / 2, 6),
            round(put_mid - spread / 2, 6), round(put_mid + spread / 2, 6)]


def tests():
    rng = random.Random(101)
    t = [
        fn("Zero rates: the gap by hand", "parity_gap", 100, 100, 1, 0, 0, 10, 8, expected=2.0, **T),
        fn("Parity holds exactly", "parity_gap", 100, 100, 1, 0, 0, 5, 5, expected=0.0, **T),
        fn("Rates and dividends", "parity_gap", 50, 45, 0.5, 0.04, 0.01, 7.0, 1.2, **T),
        fn("Negative gap: the put is rich", "parity_gap", 100, 110, 2, 0.03, 0.0, 4.0, 9.0, **T),
        fn("Implied forward by hand", "implied_forward", 100, 1, 0, 10, 8, expected=102.0, **T),
        fn("Implied forward with rates", "implied_forward", 95, 0.75, 0.05, 6.5, 4.25, **T),
        fn("Thirty-year forward", "implied_forward", 1000, 30, 0.04, 400.0, 150.0, **T),
    ]
    for i in range(3):
        S, K = round(rng.uniform(20, 500), 2), round(rng.uniform(20, 500), 2)
        Tm, r, q = round(rng.uniform(0.05, 5), 3), round(rng.uniform(-0.01, 0.08), 4), round(rng.uniform(0, 0.05), 4)
        c, p = round(rng.uniform(0, 100), 3), round(rng.uniform(0, 100), 3)
        t.append(fn(f"Random gap #{i + 1}", "parity_gap", S, K, Tm, r, q, c, p, hidden=True, **T))
        t.append(fn(f"Random forward #{i + 1}", "implied_forward", K, Tm, r, c, p, hidden=True, **T))

    t += [
        fn("Part 2: call rich, sell it", "parity_trade", 100, 100, 1, 0, 0, 10, 10.5, 7.5, 8,
           expected=[-1, 1, 1.0, -100.0, 2.0], **P2, **T),
        fn("Part 2: put rich, sell it", "parity_trade", 100, 100, 1, 0, 0, 7.5, 8, 10, 10.5,
           expected=[1, -1, -1.0, 100.0, 2.0], **P2, **T),
        fn("Part 2: the spread eats it exactly", "parity_trade", 100, 100, 1, 0, 0, 9, 9.5, 9.5, 10,
           expected=None, **P2, **T),
        fn("Part 2: mispriced inside the spread", "parity_trade", 60, 55, 0.5, 0.05, 0.02,
           *_quotes(random.Random(7), 60, 55, 0.5, 0.05, 0.02, 0.1, 0.4), **P2, **T),
        fn("Part 2: dividends make the call look rich", "parity_trade", 200, 200, 2, 0.01, 0.06,
           *_quotes(random.Random(8), 200, 200, 2, 0.01, 0.06, 0.8, 0.2), **P2, **T),
    ]
    for i in range(4):
        S, K = round(rng.uniform(20, 500), 2), round(rng.uniform(20, 500), 2)
        Tm, r, q = round(rng.uniform(0.05, 5), 3), round(rng.uniform(-0.01, 0.08), 4), round(rng.uniform(0, 0.05), 4)
        mis = rng.choice([-1, 1]) * round(rng.uniform(0.05, 2), 3)
        spread = round(rng.uniform(0.01, 2.5), 3)
        t.append(fn(f"Part 2: random quotes #{i + 1}", "parity_trade", S, K, Tm, r, q,
                    *_quotes(rng, S, K, Tm, r, q, mis, spread), hidden=True, **P2, **T))
    return t
