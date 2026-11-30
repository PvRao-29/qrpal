import random
from engine.spec import fn


def _system(rng, m, n, r, consistent=True):
    """A random m x n integer matrix of rank exactly r, and a right-hand side.

    A = B C with B (m x r) and C (r x n) each carrying a unit-triangular r x r block, so both have rank r and
    so does the product. Rows and columns are then shuffled. b = A x0 is consistent; adding 1 to an entry of b
    that belongs to a dependent row (a row outside the triangular block of B) pushes it out of the column space.
    """
    B = [[rng.randint(-2, 2) for _ in range(r)] for _ in range(m)]
    C = [[rng.randint(-2, 2) for _ in range(n)] for _ in range(r)]
    for i in range(r):
        for j in range(r):
            B[i][j] = 1 if i == j else (B[i][j] if i > j else 0)
            C[i][j] = 1 if i == j else (C[i][j] if i < j else 0)
    A = [[sum(B[i][k] * C[k][j] for k in range(r)) for j in range(n)] for i in range(m)]
    x0 = [rng.randint(-3, 3) for _ in range(n)]
    b = [sum(a * x for a, x in zip(row, x0)) for row in A]
    if not consistent:
        assert r < m
        b[rng.randrange(r, m)] += 1
    rows, cols = rng.sample(range(m), m), rng.sample(range(n), n)
    return [[A[i][j] for j in cols] for i in rows], [b[i] for i in rows]


def _answer(n, r, consistent):
    return "none" if not consistent else ("one" if r == n else "infinite")


def tests():
    rng = random.Random(11)
    F = {"tag": "Follow-up"}
    t = [
        fn("Two equations, two unknowns", "count_solutions", [[4, -5], [-2, 3]], [-13, 9], expected="one"),
        fn("Second equation is twice the first", "count_solutions", [[1, 2], [2, 4]], [3, 6], expected="infinite"),
        fn("Same left side, clashing right side", "count_solutions", [[1, 2], [2, 4]], [3, 7], expected="none"),
        fn("Tall but consistent", "count_solutions", [[1, 0], [0, 1], [1, 1]], [2, 3, 5], expected="one"),
        fn("Wide: more unknowns than equations", "count_solutions", [[1, 2, 3], [4, 5, 6]], [7, 8], expected="infinite"),
        fn("Wide and still inconsistent", "count_solutions", [[1, 2, 3], [2, 4, 6]], [1, 3], expected="none"),
        fn("Zero matrix, zero right side", "count_solutions", [[0, 0], [0, 0]], [0, 0], expected="infinite"),
        fn("Leading zero needs a row swap", "count_solutions", [[0, 2, 1], [1, 1, 0], [3, 0, 0.5]], [1, 2, 4.5], expected="one"),
        fn("Follow-up: three dependent columns", "rank", [[1, 4, 2], [2, 1, -3], [3, 5, -1]], expected=2, **F),
        fn("Follow-up: their null space is a line", "nullity", [[1, 4, 2], [2, 1, -3], [3, 5, -1]], expected=1, **F),
        fn("Follow-up: nullity counts columns, not rows", "nullity", [[1, 0, 2, 0, 1], [0, 1, 1, 0, 3]], expected=3, **F),
        fn("Follow-up: a rank-one outer product", "rank", [[2, -1, 3], [4, -2, 6], [-6, 3, -9], [1, -0.5, 1.5]], expected=1, **F),
    ]
    # hidden systems, answers known by construction: (m, n, rank, consistent)
    shapes = [(5, 5, 5, True), (5, 5, 3, False), (6, 3, 3, True), (7, 4, 2, True), (3, 6, 2, False), (3, 4, 0, False)]
    for i, (m, n, r, ok) in enumerate(shapes):
        A, b = _system(rng, m, n, r, ok)
        t.append(fn(f"Random {m}x{n} system #{i + 1}", "count_solutions", A, b, expected=_answer(n, r, ok), hidden=True))
    for i, (m, n, r) in enumerate([(6, 6, 4), (8, 3, 2), (3, 8, 3), (4, 7, 0)]):
        A, _ = _system(rng, m, n, r)
        which = "rank" if i % 2 == 0 else "nullity"
        t.append(fn(f"Follow-up: random {m}x{n} {which} #{i + 1}", which, A, expected=r if which == "rank" else n - r, hidden=True, **F))
    return t
