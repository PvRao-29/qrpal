import math
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
P2 = {"tag": "Part 2"}


def tests():
    t = [
        fn("One pick, three candidates", "win_probability", 3, 1, expected=0.5, **T),
        fn("One pick, four candidates", "win_probability", 4, 1, expected=11 / 24, **T),
        fn("Two picks, three candidates", "win_probability", 3, 2, expected=5 / 6, **T),
        fn("As many picks as candidates", "win_probability", 5, 5, expected=1.0, **T),
        fn("A single candidate", "win_probability", 1, 3, expected=1.0, **T),
        fn("Two picks, six candidates", "win_probability", 6, 2, **T),
        fn("Three picks, twenty candidates", "win_probability", 20, 3, **T),
        fn("One pick, a hundred candidates", "win_probability", 100, 1, **T),
        # Gilbert and Mosteller: with two picks the limit is 1/e + e^(-3/2)
        fn("Two picks, ten thousand candidates", "win_probability", 10000, 2, expected=math.exp(-1) + math.exp(-1.5), rtol=1e-4),
        fn("Hidden: five picks, 1000 candidates", "win_probability", 1000, 5, hidden=True, **T),
        fn("Hidden: two picks, 777 candidates", "win_probability", 777, 2, hidden=True, **T),
        fn("Hidden: ten picks, 60 candidates", "win_probability", 60, 10, hidden=True, **T),
        fn("Hidden: one pick, 5000 candidates", "win_probability", 5000, 1, hidden=True, **T),
        fn("Hidden: three picks, five candidates", "win_probability", 5, 3, hidden=True, **T),
        fn("Part 2: one pick, four candidates", "thresholds", 4, 1, expected=[2], **P2),
        fn("Part 2: a tie at the first position", "thresholds", 2, 1, expected=[1], **P2),
        fn("Part 2: one pick, a hundred candidates", "thresholds", 100, 1, expected=[38], **P2),
        fn("Part 2: two picks, a hundred candidates", "thresholds", 100, 2, **P2),
        fn("Part 2: three picks, ten candidates", "thresholds", 10, 3, **P2),
        fn("Part 2: hidden, four picks, 250 candidates", "thresholds", 250, 4, hidden=True, **P2),
        fn("Part 2: hidden, five picks, 37 candidates", "thresholds", 37, 5, hidden=True, **P2),
        fn("Part 2: hidden, more picks than needed", "thresholds", 3, 5, hidden=True, **P2),
    ]
    return t
