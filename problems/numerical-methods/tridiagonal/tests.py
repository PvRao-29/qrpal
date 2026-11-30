import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-10}
F = {"tag": "Follow-up"}


def _dominant(rng, n, margin=0.5):
    sub = [round(rng.uniform(0.05, 1), 4) * rng.choice([1, -1]) for _ in range(n - 1)]
    sup = [round(rng.uniform(0.05, 1), 4) * rng.choice([1, -1]) for _ in range(n - 1)]
    diag = [round((abs(sub[i - 1]) if i else 0) + (abs(sup[i]) if i < n - 1 else 0) + margin + rng.random(), 4)
            * rng.choice([1, -1]) for i in range(n)]
    return sub, diag, sup, [round(rng.uniform(-5, 5), 3) for _ in range(n)]


def tests():
    rng = random.Random(519)
    n = 6
    t = [
        fn("Two by two", "thomas", [1.0], [2.0, 2.0], [1.0], [3.0, 3.0], expected=[1.0, 1.0], **T),
        fn("One by one", "thomas", [], [4.0], [], [2.0], expected=[0.5], **T),
        # the second-difference matrix (-1, 2, -1) with rhs (1, 0, ..., 0, 1) is solved by all ones
        fn("Second differences", "thomas", [-1.0] * (n - 1), [2.0] * n, [-1.0] * (n - 1), [1.0] + [0.0] * (n - 2) + [1.0],
           expected=[1.0] * n, **T),
        fn("A zero first pivot", "thomas", [1.0], [0.0, 1.0], [1.0], [1.0, 2.0], expected=None),
        fn("A zero second pivot", "thomas", [1.0, 1.0], [1.0, 1.0, 3.0], [1.0, 1.0], [1.0, 2.0, 3.0], expected=None),
        # Thomas divides by 1e-20 and loses x_0 completely; with a row swap it is exact
        fn("Pivoting: a tiny leading entry", "tridiag_pivoted", [1.0, 1.0], [1e-20, 1.0, 1.0], [1.0, 2.0], [1.0, 2.0, 3.0],
           expected=[-3.0, 1.0, 2.0], **T),
        fn("Pivoting: a zero leading entry", "tridiag_pivoted", [1.0], [0.0, 1.0], [1.0], [1.0, 2.0], expected=[1.0, 1.0], **T),
        fn("Pivoting: singular", "tridiag_pivoted", [2.0], [1.0, 4.0], [2.0], [1.0, 2.0], expected=None),
        fn("Pivoting: dominant matrices need none", "tridiag_pivoted", *_dominant(rng, 8), **T),
    ]
    for i in range(2):
        t.append(fn(f"Hidden: dominant, random #{i + 1}", "thomas", *_dominant(rng, rng.randint(3, 40)), hidden=True, **T))
    t.append(fn("Hidden: dominant, n = 2000", "thomas", *_dominant(rng, 2000), hidden=True, **T))
    t.append(fn("Hidden: barely dominant", "thomas", *_dominant(rng, 300, margin=1e-3), hidden=True, **T))
    for i in range(2):
        m = rng.randint(5, 50)
        sub = [round(rng.uniform(0.5, 2), 3) * rng.choice([1, -1]) for _ in range(m - 1)]
        sup = [round(rng.uniform(0.5, 2), 3) * rng.choice([1, -1]) for _ in range(m - 1)]
        diag = [round(rng.uniform(-0.3, 0.3), 3) for _ in range(m)]
        t.append(fn(f"Hidden: pivoting, small diagonal #{i + 1}", "tridiag_pivoted", sub, diag, sup,
                    [round(rng.uniform(-1, 1), 3) for _ in range(m)], hidden=True, **T))
    m = 400
    t.append(fn("Hidden: pivoting, n = 400", "tridiag_pivoted", [1.0] * (m - 1), [1e-12 * (k % 3) for k in range(m)],
                [1.0] * (m - 1), [1.0] * m, hidden=True, **T))
    t.append(fn("Hidden: pivoting, dominant n = 2000", "tridiag_pivoted", *_dominant(rng, 2000), hidden=True, **T))

    t += [
        fn("Follow-up: a 3 x 3 circulant", "cyclic_tridiag", [1.0] * 3, [4.0] * 3, [1.0] * 3, [6.0] * 3,
           expected=[1.0, 1.0, 1.0], **T, **F),
        # 4x - x_left - x_right = 2 for all i with periodic wrap: x = 1
        fn("Follow-up: periodic second differences", "cyclic_tridiag", [-1.0] * 5, [4.0] * 5, [-1.0] * 5, [2.0] * 5,
           expected=[1.0] * 5, **T, **F),
        fn("Follow-up: unequal corners", "cyclic_tridiag", [0.5, 1.0, -1.0, 2.0], [5.0, 4.0, 6.0, 7.0],
           [1.0, -0.5, 1.5, -2.5], [1.0, 2.0, 3.0, 4.0], **T, **F),
    ]
    for i in range(2):
        m = rng.randint(3, 50)
        sub = [round(rng.uniform(-1, 1), 4) for _ in range(m)]
        sup = [round(rng.uniform(-1, 1), 4) for _ in range(m)]
        diag = [round(abs(a) + abs(b) + 0.5 + rng.random(), 4) for a, b in zip(sub, sup)]
        t.append(fn(f"Follow-up: hidden random #{i + 1}", "cyclic_tridiag", sub, diag, sup,
                    [round(rng.uniform(-5, 5), 3) for _ in range(m)], hidden=True, **T, **F))
    m = 1500
    sub = [round(rng.uniform(0.1, 1), 4) for _ in range(m)]
    sup = [round(rng.uniform(0.1, 1), 4) for _ in range(m)]
    t.append(fn("Follow-up: hidden periodic spline-like system, n = 1500", "cyclic_tridiag", sub,
                [round(a + b + 1, 4) for a, b in zip(sub, sup)], sup, [round(rng.gauss(0, 1), 3) for _ in range(m)],
                hidden=True, **T, **F))
    return t
