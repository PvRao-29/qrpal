import random
from engine.spec import fn

T = {"rtol": 1e-7, "atol": 1e-9}
P2 = {"tag": "Part 2"}
F = {"tag": "Follow-up"}


def _book(rng, S, n):
    return [[rng.choice(["call", "put"]), round(S * rng.uniform(0.6, 1.6), 1), rng.choice([0.08, 0.25, 0.5, 1, 2]),
             rng.choice([-1, 1]) * rng.randint(1, 50)] for _ in range(n)]


def tests():
    rng = random.Random(1111)
    one = [["call", 100, 1, -10]]
    mixed = [["call", 100, 1, -10], ["put", 90, 0.5, 25], ["call", 120, 2, -5]]
    t = [
        fn("Ten short textbook calls", "book_greeks", 100, 0.05, 0, 0.2, one,
           expected={"value": -104.50583572185565, "delta": -6.368306511756191, "gamma": -0.18762017345846895,
                     "vega": -375.2403469169379}, **T),
        fn("A long straddle", "book_greeks", 100, 0.05, 0, 0.2, [["call", 100, 1, 1], ["put", 100, 1, 1]], **T),
        fn("A mixed book", "book_greeks", 100, 0.03, 0.01, 0.25, mixed, **T),
        fn("An empty book", "book_greeks", 100, 0.03, 0.01, 0.25, [],
           expected={"value": 0.0, "delta": 0.0, "gamma": 0.0, "vega": 0.0}, **T),
        fn("Random book", "book_greeks", 80, 0.04, 0.02, 0.3, _book(rng, 80, 8), hidden=True, **T),
        fn("Part 2: two expiries hedge one call", "neutralize", 100, 0.05, 0, 0.2, one, ["call", 100, 0.5],
           ["put", 90, 2], **P2, **T),
        fn("Part 2: same expiry is singular", "neutralize", 100, 0.05, 0, 0.2, one, ["call", 95, 1],
           ["put", 110, 1], expected=None, **P2),
        fn("Part 2: hedge a call with itself and something else", "neutralize", 100, 0.05, 0, 0.2, one,
           ["call", 100, 1], ["call", 100, 0.25], expected=[10.0, 0.0, 0.0], **P2, **T),
        fn("Part 2: a mixed book", "neutralize", 100, 0.03, 0.01, 0.25, mixed, ["put", 95, 0.25], ["call", 105, 1.5],
           **P2, **T),
    ]
    for i in range(4):
        S = round(rng.uniform(30, 300), 2)
        h1 = [rng.choice(["call", "put"]), round(S * rng.uniform(0.8, 1.2), 1), rng.choice([0.1, 0.25, 0.5])]
        h2 = [rng.choice(["call", "put"]), round(S * rng.uniform(0.8, 1.2), 1), rng.choice([1, 1.5, 3])]
        t.append(fn(f"Part 2: random book #{i + 1}", "neutralize", S, round(rng.uniform(0, 0.08), 4),
                    round(rng.uniform(0, 0.03), 4), round(rng.uniform(0.1, 0.6), 3), _book(rng, S, rng.randint(1, 15)),
                    h1, h2, hidden=True, **P2, **T))
    t += [
        fn("Follow-up: gamma hedge one call with a shorter one", "gamma_hedge", 100, 0.05, 0, 0.2, one,
           ["call", 100, 0.25], **F, **T),
        fn("Follow-up: gamma hedge with a put", "gamma_hedge", 100, 0.03, 0.01, 0.25, mixed, ["put", 100, 1], **F, **T),
        fn("Follow-up: hedge with the same option", "gamma_hedge", 100, 0.05, 0, 0.2, one, ["call", 100, 1],
           expected=[10.0, 0.0], **F, **T),
    ]
    for i in range(2):
        S = round(rng.uniform(30, 300), 2)
        t.append(fn(f"Follow-up: random #{i + 1}", "gamma_hedge", S, 0.02, 0.0, 0.3, _book(rng, S, 6),
                    ["call", round(S, 1), 0.5], hidden=True, **F, **T))
    return t
