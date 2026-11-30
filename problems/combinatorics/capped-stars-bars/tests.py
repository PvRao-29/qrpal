import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 0}
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(1503)
    t = [
        fn("Five into three parts of at most 2", "count_capped", 5, 3, 2, expected=3),
        fn("Four digits summing to 10", "count_capped", 10, 4, 9, expected=282),     # C(13,3) - 4
        fn("The cap never binds", "count_capped", 7, 2, 100, expected=8),
        fn("Cap zero", "count_capped", 0, 5, 0, expected=1),
        fn("Too much to fit", "count_capped", 13, 4, 3, expected=0),
        fn("Exactly full", "count_capped", 12, 4, 3, expected=1),
        fn("No parts", "count_capped", 0, 0, 7, expected=1),
        fn("Three dice total 10", "dice_sum_prob", 3, 6, 10, expected=0.125, **T),
        fn("Two dice total 7", "dice_sum_prob", 2, 6, 7, expected=1 / 6, **T),
        fn("Ten dice total 35", "dice_sum_prob", 10, 6, 35, **T),
        fn("Impossible dice total", "dice_sum_prob", 4, 6, 3, expected=0.0, **T),
        fn("Coins: 5 heads in 10 (sides = 2)", "dice_sum_prob", 10, 2, 15, expected=252 / 1024, **T),
    ]
    for i in range(3):
        r = rng.randint(5, 60)
        c = rng.randint(2, 40)
        t.append(fn(f"Random caps #{i + 1}", "count_capped", rng.randint(0, r * c), r, c, hidden=True))
    t.append(fn("A huge total", "count_capped", 10 ** 12, 250, 5 * 10 ** 9, hidden=True))
    t.append(fn("300 parts, cap 100", "count_capped", 15000, 300, 100, hidden=True))
    t.append(fn("The middle of 300 dice", "dice_sum_prob", 300, 6, 1050, hidden=True, **T))
    t.append(fn("All sixes on 300 dice", "dice_sum_prob", 300, 6, 1800, expected=1 / 6 ** 300, hidden=True, **T))
    t.append(fn("Random dice #1", "dice_sum_prob", 37, 20, 400, hidden=True, **T))
    t.append(fn("Big dice", "dice_sum_prob", 120, 1000, 59000, hidden=True, **T))
    t += [
        fn("Follow-up: three ranges", "count_bounded", 10, [1, 0, 2], [4, 3, 5], expected=6, **F),
        fn("Follow-up: lows exceed the total", "count_bounded", 3, [2, 2], [5, 5], expected=0, **F),
        fn("Follow-up: negative parts", "count_bounded", 0, [-2, -2], [2, 2], expected=5, **F),
        fn("Follow-up: no parts", "count_bounded", 0, [], [], expected=1, **F),
        fn("Follow-up: equal ranges match count_capped", "count_bounded", 10, [0] * 4, [9] * 4, expected=282, **F),
    ]
    for i in range(3):
        r = rng.randint(6, 16)
        lows = [rng.randint(-20, 20) for _ in range(r)]
        highs = [l + rng.randint(0, 60) for l in lows]
        tot = rng.randint(sum(lows), sum(highs))
        t.append(fn(f"Follow-up: random ranges #{i + 1}", "count_bounded", tot, lows, highs, hidden=True, **F))
    lows = [rng.randint(-10 ** 9, 10 ** 8) for _ in range(16)]
    highs = [l + rng.randint(10 ** 8, 10 ** 9) for l in lows]
    t.append(fn("Follow-up: sixteen wide ranges", "count_bounded", (sum(lows) + sum(highs)) // 2, lows, highs,
                hidden=True, **F))
    return t
