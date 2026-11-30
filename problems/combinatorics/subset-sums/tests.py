import random
from engine.spec import fn

P = 10 ** 9 + 7
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(1519)
    t = [
        fn("Two bits", "subset_sums", [1, 2, 3, 4], expected=[1, 3, 4, 10]),
        fn("Zero bits", "subset_sums", [7], expected=[7]),
        fn("All ones, three bits", "subset_sums", [1] * 8, expected=[1, 2, 2, 4, 2, 4, 4, 8]),
        fn("Inverse, two bits", "mobius", [1, 3, 4, 10], expected=[1, 2, 3, 4]),
        fn("Inverse of powers of two", "mobius", [1, 2, 2, 4, 2, 4, 4, 8], expected=[1] * 8),
        fn("Disjoint pairs, small", "count_disjoint_pairs", [1, 2, 3, 0], 2, expected=4),
        fn("Disjoint pairs, all empty", "count_disjoint_pairs", [0, 0, 0], 3, expected=3),
        fn("Disjoint pairs, none", "count_disjoint_pairs", [3, 3, 1], 2, expected=0),
        fn("Disjoint pairs, one item", "count_disjoint_pairs", [5], 3, expected=0),
    ]
    for i, b in enumerate([8, 12, 16]):
        f = [rng.randint(-10 ** 9, 10 ** 9) for _ in range(1 << b)]
        t.append(fn(f"Random {b}-bit transform", "subset_sums", f, hidden=True))
    for i, b in enumerate([10, 16]):
        g = [rng.randint(-10 ** 9, 10 ** 9) for _ in range(1 << b)]
        t.append(fn(f"Random {b}-bit inverse", "mobius", g, hidden=True))
    t.append(fn("Random pairs, 2000 items", "count_disjoint_pairs", [rng.randrange(1 << 9) for _ in range(2000)], 9,
                hidden=True))
    t.append(fn("Sparse features, 10^5 items", "count_disjoint_pairs",
                [sum(1 << k for k in range(10) if rng.random() < 0.2) for _ in range(10 ** 5)], 10, hidden=True))
    t.append(fn("16 features, 10^5 items", "count_disjoint_pairs",
                [sum(1 << k for k in range(16) if rng.random() < 0.15) for _ in range(10 ** 5)], 16, hidden=True))
    t += [
        fn("Follow-up: three items, two bits", "subsets_covering", [1, 2, 3], 2, P, expected=5, **F),
        fn("Follow-up: nobody has bit 1", "subsets_covering", [1, 1, 0], 2, P, expected=0, **F),
        fn("Follow-up: the full mask twice", "subsets_covering", [3, 3], 2, P, expected=3, **F),
        fn("Follow-up: random small", "subsets_covering", [rng.randrange(16) for _ in range(12)], 4, P, **F),
        fn("Follow-up: 2000 items, 10 bits", "subsets_covering",
           [sum(1 << k for k in range(10) if rng.random() < 0.3) for _ in range(2000)], 10, P, hidden=True, **F),
        fn("Follow-up: 10^5 items, 16 bits", "subsets_covering",
           [sum(1 << k for k in range(16) if rng.random() < 0.1) for _ in range(10 ** 5)], 16, 998244353, hidden=True, **F),
    ]
    return t
