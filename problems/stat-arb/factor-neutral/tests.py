import random
from engine.spec import fn

T = {"rtol": 1e-8, "atol": 1e-12}
FU = {"tag": "Follow-up"}

A = [0.03, 0.01, -0.02, 0.04, -0.01]
B = [[1.2, 1], [0.8, 0], [1.0, 1], [1.5, 0], [0.5, 0]]
D = [0.04, 0.01, 0.09, 0.04, 0.02]


def universe(rng, n, n_sectors, with_ones=False, with_size=True):
    alpha = [round(rng.gauss(0, 0.02), 5) for _ in range(n)]
    rows = []
    for i in range(n):
        s = i % n_sectors if i < n_sectors else rng.randrange(n_sectors)    # every sector has a member
        row = [round(rng.uniform(0.4, 1.8), 3)] + [1 if s == j else 0 for j in range(n_sectors)]
        if with_size:
            row.append(round(rng.gauss(0, 1), 3))
        if with_ones:
            row.append(1)
        rows.append(row)
    d = [round(rng.uniform(0.01, 0.16), 4) for _ in range(n)]
    return alpha, rows, d


def tests():
    rng = random.Random(9511)
    u1 = universe(rng, 30, 3)
    u2 = universe(rng, 120, 6)
    u3 = universe(rng, 200, 8)
    bad = universe(rng, 40, 4, with_ones=True)          # sector dummies plus a column of ones: collinear
    return [
        fn("Worked example", "neutralise", A, B, **T),
        fn("A column of ones only: demeaning", "neutralise", [1, 2, 6], [[1], [1], [1]], expected=[-2.0, -1.0, 3.0], **T),
        fn("Alpha already a factor bet: nothing left", "neutralise", [2.4, 1.6, 2.0], [[1.2], [0.8], [1.0]], expected=[0.0, 0.0, 0.0], **T),
        fn("Alpha orthogonal to the exposures: unchanged", "neutralise", [1, -1, 0], [[1], [1], [1]], expected=[1.0, -1.0, 0.0], **T),
        fn("Sector dummies plus an intercept are collinear", "neutralise", A, [[1, 1, 0], [1, 0, 1], [1, 1, 0], [1, 0, 1], [1, 0, 1]], expected=None),
        fn("More factors than stocks", "neutralise", [0.1, 0.2], [[1, 0.5, 2], [1, 1.5, 1]], expected=None),
        fn("No exposures at all", "neutralise", [0.1, -0.2], [[], []], expected=[0.1, -0.2], **T),
        fn("30 names, beta + 3 sectors + size", "neutralise", u1[0], u1[1], **T),
        fn("120 names, 8 factors, hidden", "neutralise", u2[0], u2[1], hidden=True, **T),
        fn("200 names, 10 factors, hidden", "neutralise", u3[0], u3[1], hidden=True, **T),
        fn("Collinear exposures in a real-sized book, hidden", "neutralise", bad[0], bad[1], hidden=True, expected=None),

        fn("Follow-up: worked example", "neutral_mv_portfolio", A, B, D, **FU, **T),
        fn("Follow-up: equal risk is neutralise divided by d", "neutral_mv_portfolio", [1, 2, 6], [[1], [1], [1]], [0.5, 0.5, 0.5],
           expected=[-4.0, -2.0, 6.0], **FU, **T),
        fn("Follow-up: collinear exposures", "neutral_mv_portfolio", A, [[1, 1, 0], [1, 0, 1], [1, 1, 0], [1, 0, 1], [1, 0, 1]], D,
           expected=None, **FU),
        fn("Follow-up: 30 names", "neutral_mv_portfolio", *u1, **FU, **T),
        fn("Follow-up: 120 names, hidden", "neutral_mv_portfolio", *u2, hidden=True, **FU, **T),
        fn("Follow-up: 200 names, hidden", "neutral_mv_portfolio", *u3, hidden=True, **FU, **T),
    ]
