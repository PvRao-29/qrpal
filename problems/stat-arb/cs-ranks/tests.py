import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
FU = {"tag": "Follow-up"}

V = [0.5, -1.2, 0.5, 2.0, None, 0.1]


def universe(rng, n, missing=0.05, tie_grid=None):
    out = []
    for _ in range(n):
        if rng.random() < missing:
            out.append(None)
        elif tie_grid:
            out.append(rng.choice(tie_grid))
        else:
            out.append(round(rng.gauss(0, 1), 4))
    return out


def tests():
    rng = random.Random(9506)
    u1 = universe(rng, 30)
    u2 = universe(rng, 500, 0.1, [-2, -1, -0.5, 0, 0.5, 1, 2])      # heavy ties (a coarse score)
    u3 = universe(rng, 2000, 0.02)
    sectors = ["tech", "fin", "energy", "health", "utilities", "staples"]
    g1 = [rng.choice(sectors) for _ in u1]
    g3 = [rng.choice(sectors) for _ in u3]
    g3[17] = "lonely"
    return [
        fn("Worked example: ranks", "average_ranks", V, expected=[3.5, 1.0, 3.5, 5.0, None, 2.0], **T),
        fn("Worked example: weights", "rank_weights", V, expected=[1 / 12, -1 / 3, 1 / 12, 1 / 3, 0.0, -1 / 6], **T),
        fn("Distinct values", "average_ranks", [30, 10, 20], expected=[3.0, 1.0, 2.0], **T),
        fn("All tied", "average_ranks", [7, 7, 7, 7], expected=[2.5, 2.5, 2.5, 2.5], **T),
        fn("All tied: no weights", "rank_weights", [7, 7, 7, 7], expected=None),
        fn("A single name", "rank_weights", [None, 3.0, None], expected=None),
        fn("Two names", "rank_weights", [5, -5], expected=[0.5, -0.5], **T),
        fn("Outliers do not matter", "rank_weights", [1, 2, 3, 1000], expected=[-0.375, -0.125, 0.125, 0.375], **T),
        fn("Nothing present", "average_ranks", [None, None], expected=[None, None]),
        fn("Thirty names: ranks", "average_ranks", u1, **T),
        fn("Thirty names: weights", "rank_weights", u1, **T),
        fn("A coarse score with heavy ties, hidden", "rank_weights", u2, hidden=True, **T),
        fn("A coarse score: ranks, hidden", "average_ranks", u2, hidden=True, **T),
        fn("Two thousand names, hidden", "rank_weights", u3, hidden=True, **T),

        fn("Follow-up: worked example", "demean_by_group", [1, 2, 3, 6, None, 5], ["tech", "fin", "tech", "fin", "tech", "energy"],
           expected=[-1.0, -2.0, 1.0, 2.0, None, 0.0], **FU, **T),
        fn("Follow-up: one group is plain demeaning", "demean_by_group", [1, 2, 6], ["a", "a", "a"], expected=[-2.0, -1.0, 3.0], **FU, **T),
        fn("Follow-up: a group with only a missing value", "demean_by_group", [None, 4, 8], ["x", "y", "y"], expected=[None, -2.0, 2.0], **FU, **T),
        fn("Follow-up: thirty names in sectors", "demean_by_group", u1, g1, **FU, **T),
        fn("Follow-up: two thousand names, hidden", "demean_by_group", u3, g3, hidden=True, **FU, **T),
    ]
