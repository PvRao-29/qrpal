import math
import random
from engine.spec import fn

U = {"compare": "unordered"}
F = {"tag": "Follow-up"}


def _N(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


def _bs(S, K, T, r, q, v, kind):
    sd = v * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + v * v / 2) * T) / sd
    c = S * math.exp(-q * T) * _N(d1) - K * math.exp(-r * T) * _N(d1 - sd)
    return c if kind == "call" else c - S * math.exp(-q * T) + K * math.exp(-r * T)


def _chain(rng, kind, n, bumps):
    S = round(rng.uniform(50, 200), 2)
    T, r, q, v = round(rng.uniform(0.1, 3), 3), round(rng.uniform(-0.01, 0.08), 4), round(rng.uniform(0, 0.04), 4), round(rng.uniform(0.15, 0.5), 3)
    ks = sorted({round(S * math.exp(rng.uniform(-0.6, 0.6)), 1) for _ in range(n)})
    px = [round(_bs(S, k, T, r, q, v, kind), 6) for k in ks]
    for _ in range(bumps):
        i = rng.randrange(len(px))
        px[i] = round(px[i] + rng.choice([-1, 1]) * rng.uniform(0.05, 3), 6)
    return [S, T, r, q, ks, px]


def tests():
    rng = random.Random(404)
    t = [
        fn("A clean convex chain", "call_violations", 100, 1, 0, 0, [90, 100, 110], [12, 5, 1], expected=[], **U),
        fn("Middle price too high: butterfly", "call_violations", 100, 1, 0, 0, [90, 100, 110], [12, 7, 1],
           expected=[["butterfly", 1]], **U),
        fn("Below intrinsic", "call_violations", 100, 1, 0, 0, [90, 100], [9, 2], expected=[["lower", 0]], **U),
        fn("Higher strike costs more", "call_violations", 100, 1, 0, 0, [100, 120], [3, 4], expected=[["spread", 0]], **U),
        fn("Above the stock", "call_violations", 100, 1, 0.0, 0.05, [1, 50], [99, 60],
           expected=[["upper", 0]], **U),
        fn("Spread wider than the strikes allow", "call_violations", 100, 1, 0.1, 0, [100, 105], [12, 6],
           expected=[["spread-bound", 0]], **U),
        fn("Negative price", "call_violations", 100, 1, 0, 0, [300], [-0.01], expected=[["lower", 0]], **U),
        fn("Uneven strikes: still convex", "call_violations", 100, 1, 0, 0, [80, 100, 105], [22, 6, 4], expected=[], **U),
        fn("Uneven strikes: a hidden butterfly", "call_violations", 100, 1, 0, 0, [80, 100, 105], [22, 6, 1.5],
           expected=[["butterfly", 1]], **U),
        fn("Black-Scholes chain is clean", "call_violations", *_chain(random.Random(1), "call", 25, 0), expected=[], **U),
        fn("A chain with two bad quotes", "call_violations", *_chain(random.Random(2), "call", 20, 2), **U),
    ]
    for i in range(4):
        t.append(fn(f"Random chain #{i + 1}", "call_violations", *_chain(rng, "call", rng.randint(5, 40),
                                                                           rng.randint(0, 4)), hidden=True, **U))
    t += [
        fn("Follow-up: puts, a clean chain", "put_violations", 100, 1, 0, 0, [90, 100, 110], [1, 5, 12], expected=[], **U, **F),
        fn("Follow-up: puts, a jump too steep", "put_violations", 100, 1, 0, 0, [90, 100, 110], [1, 2, 13],
           expected=[["spread-bound", 1]], **U, **F),
        fn("Follow-up: puts, concave", "put_violations", 100, 1, 0, 0, [90, 100, 110], [1, 8, 12],
           expected=[["butterfly", 1]], **U, **F),
        fn("Follow-up: puts, decreasing", "put_violations", 100, 1, 0, 0, [90, 100], [5, 4], expected=[["spread", 0]], **U, **F),
        fn("Follow-up: puts, above the strike's bond", "put_violations", 100, 2, 0.05, 0, [100], [95],
           expected=[["upper", 0]], **U, **F),
        fn("Follow-up: Black-Scholes puts are clean", "put_violations", *_chain(random.Random(3), "put", 25, 0),
           expected=[], **U, **F),
    ]
    for i in range(3):
        t.append(fn(f"Follow-up: random put chain #{i + 1}", "put_violations",
                    *_chain(rng, "put", rng.randint(5, 40), rng.randint(0, 4)), hidden=True, **U, **F))
    return t
