import math
import random
from engine.spec import fn

F = {"tag": "Follow-up"}
PRIMES = [2, 3, 5, 7, 11, 13, 101, 997, 10007, 99991]


def tests():
    rng = random.Random(1522)
    t = [
        fn("C(10, 3) mod 7", "binom_mod", 10, 3, 7, expected=1),
        fn("C(1000, 500) mod 13", "binom_mod", 1000, 500, 13, expected=math.comb(1000, 500) % 13),
        fn("Huge n, mod 2", "binom_mod", 10 ** 18, 10 ** 9, 2, expected=0),
        fn("k > n", "binom_mod", 5, 7, 3, expected=0),
        fn("Negative k", "binom_mod", 5, -1, 3, expected=0),
        fn("C(n, 0)", "binom_mod", 10 ** 18, 0, 99991, expected=1),
        fn("A power of two minus one, mod 2", "binom_mod", 2 ** 60 - 1, 12345, 2, expected=1),
        fn("Odd entries of row 10", "row_nonzero", 10, 2, expected=4),
        fn("Row 100 mod 3", "row_nonzero", 100, 3, expected=12),
        fn("Row 0", "row_nonzero", 0, 5, expected=1),
        fn("Row p - 1 (nothing vanishes)", "row_nonzero", 96, 97, expected=97),
    ]
    for i in range(4):
        p = rng.choice(PRIMES)
        n = rng.randint(100, 1500)
        t.append(fn(f"Random small n #{i + 1}", "binom_mod", n, rng.randint(0, n), p, hidden=True))
    for i in range(4):
        p = rng.choice(PRIMES)
        n = rng.randint(10 ** 15, 10 ** 18)
        k = rng.randint(0, 3000) if i % 2 else n - rng.randint(0, 3000)
        t.append(fn(f"Huge n, small k or n - k #{i + 1}", "binom_mod", n, k, p, hidden=True))
    t.append(fn("Huge n and k", "binom_mod", 10 ** 18 - 11, 4 * 10 ** 17 + 3, 99991, hidden=True))
    t.append(fn("Row of 10^18 mod 7", "row_nonzero", 10 ** 18, 7, hidden=True))
    t.append(fn("Random row", "row_nonzero", rng.randint(500, 1500), rng.choice(PRIMES[:6]), hidden=True))
    t.append(fn("Row 2^59 - 1 mod 2", "row_nonzero", 2 ** 59 - 1, 2, expected=2 ** 59, hidden=True))
    t += [
        fn("Follow-up: 120 = 2^3 x 15", "binom_valuation", 10, 3, 2, expected=3, **F),
        fn("Follow-up: no carries", "binom_valuation", 100, 50, 5, expected=0, **F),
        fn("Follow-up: C(100, 50), p = 3", "binom_valuation", 100, 50, 3, expected=4, **F),
        fn("Follow-up: zero coefficient", "binom_valuation", 4, 9, 2, expected=None, **F),
        fn("Follow-up: central binomial, p = 2", "binom_valuation", 2 ** 40, 2 ** 39, 2, expected=1, **F),
        fn("Follow-up: random small", "binom_valuation", 1800, 777, 7, hidden=True, **F),
        fn("Follow-up: huge, large prime", "binom_valuation", 10 ** 18, 3 * 10 ** 17 + 5, 999999937, hidden=True, **F),
        fn("Follow-up: huge, p = 2", "binom_valuation", 10 ** 18 + 9, 5 * 10 ** 17 - 1, 2, hidden=True, **F),
    ]
    return t
