import random
from engine.spec import fn

F = {"tag": "Follow-up"}

# the statement example: 12 observations, 4 groups of 3, test on every pair
PLAIN = [
    [[[0, 6]], [[6, 12]]],
    [[[0, 3], [6, 9]], [[3, 6], [9, 12]]],
    [[[0, 3], [9, 12]], [[3, 9]]],
    [[[3, 9]], [[0, 3], [9, 12]]],
    [[[3, 6], [9, 12]], [[0, 3], [6, 9]]],
    [[[6, 12]], [[0, 6]]],
]
PURGED_1 = [
    [[[0, 6]], [[7, 12]]],
    [[[0, 3], [6, 9]], [[4, 5], [10, 12]]],
    [[[0, 3], [9, 12]], [[4, 8]]],
    [[[3, 9]], [[0, 2], [10, 12]]],
    [[[3, 6], [9, 12]], [[0, 2], [7, 8]]],
    [[[6, 12]], [[0, 5]]],
]
# horizon 2: a training block of 3 squeezed between two test blocks disappears
PURGED_2 = [
    [[[0, 6]], [[8, 12]]],
    [[[0, 3], [6, 9]], [[11, 12]]],
    [[[0, 3], [9, 12]], [[5, 7]]],
    [[[3, 9]], [[0, 1], [11, 12]]],
    [[[3, 6], [9, 12]], [[0, 1]]],
    [[[6, 12]], [[0, 4]]],
]


def tests():
    rng = random.Random(808)
    t = [
        fn("Six groups, two held out: splits", "n_splits", 6, 2, expected=15),
        fn("Six groups, two held out: paths", "n_paths", 6, 2, expected=5),
        fn("Ten groups, two held out: splits", "n_splits", 10, 2, expected=45),
        fn("Ten groups, two held out: paths", "n_paths", 10, 2, expected=9),
        fn("One group held out is k-fold: splits", "n_splits", 8, 1, expected=8),
        fn("One group held out is k-fold: one path", "n_paths", 8, 1, expected=1),
        fn("All but one held out: paths", "n_paths", 5, 4, expected=4),
        fn("Ten groups, three held out: paths", "n_paths", 10, 3, expected=36),
        fn("Statement example", "cpcv_splits", 12, 4, 2, expected=PLAIN),
        # groups of sizes 3, 2, 2
        fn("Uneven groups, one held out", "cpcv_splits", 7, 3, 1,
           expected=[[[[0, 3]], [[3, 7]]], [[[3, 5]], [[0, 3], [5, 7]]], [[[5, 7]], [[0, 5]]]]),
        # groups [0, 2), [2, 4), [4, 5): three of them, two held out
        fn("Two of three held out", "cpcv_splits", 5, 3, 2,
           expected=[[[[0, 4]], [[4, 5]]], [[[0, 2], [4, 5]], [[2, 4]]], [[[2, 5]], [[0, 2]]]]),
        fn("Five single observations, test on pairs", "cpcv_splits", 5, 5, 2),
        fn("Three of five held out", "cpcv_splits", 11, 5, 3),
    ]
    for i, (g, k) in enumerate([(16, 8), (30, 4), (60, 30), (25, 24)]):
        t.append(fn(f"Large count #{i + 1}: splits", "n_splits", g, k, hidden=True))
        t.append(fn(f"Large count #{i + 1}: paths", "n_paths", g, k, hidden=True))
    for i, (lo, hi, gmax) in enumerate([(20, 60, 6), (60, 300, 8), (300, 2000, 10), (50, 400, 12)]):
        g = rng.randint(3, gmax)
        k = rng.randint(1, g - 1)
        n = rng.randint(max(lo, g), hi)
        t.append(fn(f"Random splits #{i + 1}", "cpcv_splits", n, g, k, hidden=True))
    t.append(fn("Six groups, two held out, a year of days", "cpcv_splits", 252, 6, 2, hidden=True))

    t += [
        fn("Follow-up: statement example, horizon 1", "cpcv_purged", 12, 4, 2, 1, expected=PURGED_1, **F),
        fn("Follow-up: horizon 0 purges nothing", "cpcv_purged", 12, 4, 2, 0, expected=PLAIN, **F),
        fn("Follow-up: horizon 2 swallows a training block", "cpcv_purged", 12, 4, 2, 2, expected=PURGED_2, **F),
        # groups 3, 2, 2 with horizon 1; the middle fold's left block loses 2, its right block loses 5
        fn("Follow-up: uneven groups, one held out", "cpcv_purged", 7, 3, 1, 1,
           expected=[[[[0, 3]], [[4, 7]]], [[[3, 5]], [[0, 2], [6, 7]]], [[[5, 7]], [[0, 4]]]], **F),
        fn("Follow-up: nothing survives a long horizon", "cpcv_purged", 6, 3, 1, 4,
           expected=[[[[0, 2]], []], [[[2, 4]], []], [[[4, 6]], []]], **F),
        fn("Follow-up: three of five held out, horizon 1", "cpcv_purged", 11, 5, 3, 1, **F),
    ]
    for i, (lo, hi, gmax, hmax) in enumerate([(30, 80, 6, 4), (80, 400, 8, 10), (400, 3000, 10, 25),
                                              (40, 120, 12, 6), (100, 200, 7, 40)]):
        g = rng.randint(3, gmax)
        k = rng.randint(1, g - 1)
        n = rng.randint(max(lo, g), hi)
        t.append(fn(f"Follow-up: random purged splits #{i + 1}", "cpcv_purged", n, g, k, rng.randint(1, hmax),
                    hidden=True, **F))
    # groups of 15 and horizon 9: a single training group between two test groups (15 - 18 < 0) disappears
    t.append(fn("Follow-up: labels longer than half a group", "cpcv_purged", 120, 8, 3, 9, hidden=True, **F))
    t.append(fn("Follow-up: six groups, two held out, a year of days, 5-day labels", "cpcv_purged", 252, 6, 2, 5,
                hidden=True, **F))
    return t
