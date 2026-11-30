import random
from engine.spec import fn

F = {"tag": "Follow-up"}
P1, P2, P3 = 1000000007, 998244353, 2147483647


def tests():
    rng = random.Random(1506)
    t = [
        fn("Inverse of 3 mod 7", "mod_inverse", 3, 7, expected=5),
        fn("Negative a", "mod_inverse", -3, 7, expected=2),
        fn("No inverse", "mod_inverse", 4, 6, expected=None),
        fn("Modulo 1", "mod_inverse", 5, 1, expected=0),
        fn("Inverse of 2 mod 10^9 + 7", "mod_inverse", 2, P1, expected=500000004),
        fn("Coprime moduli", "crt", [2, 3, 2], [3, 5, 7], expected=[23, 105]),
        fn("Shared factor, consistent", "crt", [1, 3], [4, 6], expected=[9, 12]),
        fn("Shared factor, inconsistent", "crt", [1, 2], [4, 6], expected=None),
        fn("No congruences", "crt", [], [], expected=[0, 1]),
        fn("Residues out of range", "crt", [-1, 17], [6, 4], expected=[5, 12]),
        fn("A repeated condition", "crt", [3, 3, 8], [5, 5, 10], expected=[8, 10]),
        fn("Modulus 1 is no condition", "crt", [7, 4], [1, 9], expected=[4, 9]),
    ]
    for i in range(3):
        m = rng.randint(10 ** 12, 10 ** 18)
        a = rng.randint(-10 ** 18, 10 ** 18)
        t.append(fn(f"Random inverse #{i + 1}", "mod_inverse", a, m, hidden=True))
    t.append(fn("A product of two primes", "mod_inverse", 123456789123, P1 * P2, hidden=True))
    t.append(fn("Shares a prime with the modulus", "mod_inverse", 3 * P1, P1 * P2, expected=None, hidden=True))
    # hidden systems built from a known solution (consistent) and with one residue nudged (usually inconsistent)
    primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, P1, P2, P3]
    for i in range(4):
        x = rng.randint(0, 10 ** 30)
        mods = []
        for _ in range(rng.randint(3, 12)):
            m = 1
            for _ in range(rng.randint(1, 4)):
                f = rng.choice(primes) ** rng.randint(1, 3)
                if m * f <= 10 ** 18:
                    m *= f
            mods.append(m)
        res = [x % m + m * rng.randint(-3, 3) for m in mods]
        if i % 2:
            res[0] += 1
        t.append(fn(f"Random system #{i + 1}", "crt", res, mods, hidden=True))
    mods = [rng.randint(2, 10 ** 18) for _ in range(50)]
    x = rng.randint(0, 10 ** 200)
    t.append(fn("Fifty random moduli up to 10^18", "crt", [x % m for m in mods], mods, hidden=True))
    t += [
        fn("Follow-up: H_3 mod 7", "harmonic_mod", 3, 7, expected=3, **F),
        fn("Follow-up: H_1", "harmonic_mod", 1, P1, expected=1, **F),
        fn("Follow-up: H_4 mod 10^9 + 7", "harmonic_mod", 4, P1, expected=25 * pow(12, P1 - 2, P1) % P1, **F),
        fn("Follow-up: H_1000", "harmonic_mod", 1000, P2, hidden=True, **F),
        fn("Follow-up: random n", "harmonic_mod", rng.randint(10 ** 5, 10 ** 6), P1, hidden=True, **F),
        fn("Follow-up: ten million terms", "harmonic_mod", 10 ** 7, P3, hidden=True, **F),
    ]
    return t
