import math
import random
from engine.spec import fn

T = {"rtol": 1e-8, "atol": 1e-10}
Pq = {"rtol": 1e-9, "atol": 1e-14}
P2 = {"tag": "Part 2"}
F = {"tag": "Follow-up"}


def _call(S, K, Tm, r, q, v):
    N = lambda x: 0.5 * math.erfc(-x / math.sqrt(2))
    s = v * math.sqrt(Tm)
    d1 = (math.log(S / K) + (r - q) * Tm) / s + s / 2
    return S * math.exp(-q * Tm) * N(d1) - K * math.exp(-r * Tm) * N(d1 - s)


def _args(rng):
    S = round(rng.uniform(20, 300), 2)
    return [S, round(S * rng.uniform(0.6, 1.5), 2), round(S * rng.uniform(0.5, 0.98), 2), round(rng.uniform(0.05, 3), 3),
            round(rng.uniform(-0.01, 0.08), 4), round(rng.uniform(0, 0.04), 4), round(rng.uniform(0.1, 0.6), 3)]


def tests():
    rng = random.Random(1717)
    t = [
        fn("Barrier below the strike", "down_and_out_call", 100, 100, 90, 1, 0.05, 0, 0.2, **T),
        fn("Barrier above the strike", "down_and_out_call", 100, 90, 95, 0.5, 0.03, 0.01, 0.3, **T),
        fn("Already touched: dead", "down_and_out_call", 100, 100, 100, 1, 0.05, 0, 0.2, expected=0.0, **T),
        fn("Below the barrier: dead", "down_and_out_call", 80, 100, 90, 1, 0.05, 0, 0.2, expected=0.0, **T),
        fn("A far barrier is almost vanilla", "down_and_out_call", 100, 100, 10, 1, 0.05, 0, 0.2,
           expected=_call(100, 100, 1, 0.05, 0, 0.2), **T),
        fn("Barrier one percent away", "down_and_out_call", 100, 100, 99, 1, 0.05, 0, 0.2, **T),
        fn("High vol, long dated", "down_and_out_call", 50, 40, 30, 5, 0.02, 0.03, 0.8, **T),
        fn("Deep in the money, barrier above strike", "down_and_out_call", 200, 70, 150, 0.25, 0.01, 0.0, 0.25, **T),
    ]
    for i in range(4):
        t.append(fn(f"Random knock-out #{i + 1}", "down_and_out_call", *_args(rng), hidden=True, **T))
    t += [
        fn("Part 2: knock-in, barrier below strike", "down_and_in_call", 100, 100, 90, 1, 0.05, 0, 0.2, **P2, **T),
        fn("Part 2: already knocked in", "down_and_in_call", 100, 100, 100, 1, 0.05, 0, 0.2,
           expected=_call(100, 100, 1, 0.05, 0, 0.2), **P2, **T),
        fn("Part 2: knock-in, barrier above strike", "down_and_in_call", 100, 90, 95, 0.5, 0.03, 0.01, 0.3, **P2, **T),
        fn("Part 2: far barrier, almost worthless", "down_and_in_call", 100, 100, 40, 0.5, 0.05, 0, 0.2, **P2, **T),
    ]
    for i in range(3):
        t.append(fn(f"Part 2: random knock-in #{i + 1}", "down_and_in_call", *_args(rng), hidden=True, **P2, **T))
    t += [
        fn("Follow-up: driftless touch", "barrier_hit_prob", 100, 90, 1, 0.0, 0.0, 0.2, **F, **Pq),
        fn("Follow-up: already below", "barrier_hit_prob", 100, 100, 1, 0.0, 0.0, 0.2, expected=1.0, **F, **Pq),
        fn("Follow-up: far barrier, rare touch", "barrier_hit_prob", 100, 40, 0.5, 0.05, 0.0, 0.2, **F, **Pq),
        fn("Follow-up: with drift", "barrier_hit_prob", 100, 80, 2, 0.08, 0.0, 0.3, **F, **Pq),
    ]
    for i in range(2):
        a = _args(rng)
        t.append(fn(f"Follow-up: random #{i + 1}", "barrier_hit_prob", a[0], a[2], *a[3:], hidden=True, **F, **Pq))
    return t
