import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(31)
    t = [
        fn("Rolling window", "walk_forward", 10, 4, 2, False, expected=[[0, 4, 4, 6], [2, 6, 6, 8], [4, 8, 8, 10]]),
        fn("Anchored window", "walk_forward", 10, 4, 2, True, expected=[[0, 4, 4, 6], [0, 6, 6, 8], [0, 8, 8, 10]]),
        fn("Leftover tail is not tested", "walk_forward", 11, 4, 3, False, expected=[[0, 4, 4, 7], [3, 7, 7, 10]]),
        fn("Too short for one split", "walk_forward", 5, 4, 2, False, expected=[]),
        fn("One step ahead", "walk_forward", 6, 3, 1, False, expected=[[0, 3, 3, 4], [1, 4, 4, 5], [2, 5, 5, 6]]),
        fn("Test block longer than the training window", "walk_forward", 10, 2, 4, False,
           expected=[[0, 2, 2, 6], [4, 6, 6, 10]]),
    ]
    for i in range(4):
        tr, te = rng.randint(2, 40), rng.randint(1, 15)
        n = tr + te * rng.randint(2, 12) + rng.randint(0, te - 1)
        t.append(fn(f"Random splits #{i + 1}", "walk_forward", n, tr, te, i % 2 == 1, hidden=True))
    t.append(fn("Ten years of days, monthly re-fit", "walk_forward", 2520, 252, 21, False, hidden=True))

    t += [
        fn("Follow-up: statement example", "purged_kfold", 10, 3, 1, 1,
           expected=[[0, 4, [6, 7, 8, 9]], [4, 7, [0, 1, 2, 9]], [7, 10, [0, 1, 2, 3, 4, 5]]], **F),
        fn("Follow-up: plain k-fold (nothing removed)", "purged_kfold", 10, 3, 0, 0,
           expected=[[0, 4, [4, 5, 6, 7, 8, 9]], [4, 7, [0, 1, 2, 3, 7, 8, 9]], [7, 10, [0, 1, 2, 3, 4, 5, 6]]], **F),
        fn("Follow-up: purge only, horizon 2", "purged_kfold", 12, 4, 2, 0,
           expected=[[0, 3, [5, 6, 7, 8, 9, 10, 11]], [3, 6, [0, 8, 9, 10, 11]], [6, 9, [0, 1, 2, 3, 11]],
                     [9, 12, [0, 1, 2, 3, 4, 5, 6]]], **F),
        fn("Follow-up: embargo only", "purged_kfold", 12, 4, 0, 2,
           expected=[[0, 3, [5, 6, 7, 8, 9, 10, 11]], [3, 6, [0, 1, 2, 8, 9, 10, 11]], [6, 9, [0, 1, 2, 3, 4, 5, 11]],
                     [9, 12, [0, 1, 2, 3, 4, 5, 6, 7, 8]]], **F),
        fn("Follow-up: uneven folds", "purged_kfold", 7, 3, 1, 1,
           expected=[[0, 3, [5, 6]], [3, 5, [0, 1]], [5, 7, [0, 1, 2, 3]]], **F),
        fn("Follow-up: the horizon swallows the training set", "purged_kfold", 6, 2, 5, 0,
           expected=[[0, 3, []], [3, 6, []]], **F),
        fn("Follow-up: leave one out", "purged_kfold", 5, 5, 1, 0,
           expected=[[0, 1, [2, 3, 4]], [1, 2, [3, 4]], [2, 3, [0, 4]], [3, 4, [0, 1]], [4, 5, [0, 1, 2]]], **F),
    ]
    for i, (lo, hi) in enumerate([(20, 60), (60, 200), (60, 200), (200, 500)]):
        n = rng.randint(lo, hi)
        t.append(fn(f"Follow-up: random folds #{i + 1}", "purged_kfold", n, rng.randint(2, 9), rng.randint(0, 7),
                    rng.randint(0, 6), hidden=True, **F))
    return t
