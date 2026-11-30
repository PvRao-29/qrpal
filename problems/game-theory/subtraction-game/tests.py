import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(3603)
    t = [
        fn("Take 1, 2 or 3: n mod 4", "grundy", 10, [1, 2, 3], expected=2),
        fn("Take 1, 3 or 4: a lost heap of 7", "grundy", 7, [1, 3, 4], expected=0),
        # values of {1, 3, 4} repeat with period 7: 0 1 0 1 2 3 2
        fn("Take 1, 3 or 4: a heap of 100", "grundy", 100, [1, 3, 4], expected=0),
        fn("Nim heap", "grundy", 5, None, expected=5),
        fn("Empty heap", "grundy", 0, [2, 5], expected=0),
        fn("Heap too small to move", "grundy", 1, [2, 5], expected=0),
        fn("Nim: 3, 4, 5", "winning_move", [3, 4, 5], None, expected=[0, 2]),
        fn("Nim: 1, 2, 3 is lost", "winning_move", [1, 2, 3], None, expected=None),
        fn("Subtraction 1-3: 5 and 6", "winning_move", [5, 6], [1, 2, 3], expected=[0, 3]),
        fn("All heaps empty", "winning_move", [0, 0, 0], [1, 2], expected=None),
        fn("One Nim heap: take it all", "winning_move", [9], None, expected=[0, 9]),
        fn("Take 2 or 5", "winning_move", [7, 11, 4], [2, 5]),
        fn("Take 1, 3 or 4: two heaps", "winning_move", [13, 30], [1, 3, 4]),
    ]
    for i in range(4):
        moves = sorted(rng.sample(range(1, 13), rng.randint(2, 5)))
        t.append(fn(f"Random subtraction set #{i + 1}", "grundy", rng.randint(200, 50000), moves, hidden=True))
    for i in range(3):
        heaps = [rng.randint(0, 12) for _ in range(rng.randint(2, 4))]
        t.append(fn(f"Random Nim position #{i + 1}", "winning_move", heaps, None, hidden=True))
    for i in range(4):
        moves = sorted(rng.sample(range(1, 10), rng.randint(2, 4)))
        heaps = [rng.randint(0, 40) for _ in range(rng.randint(2, 3))]
        t.append(fn(f"Random small game #{i + 1}", "winning_move", heaps, moves, hidden=True))
    for i in range(2):
        moves = sorted(rng.sample(range(1, 20), rng.randint(3, 6)))
        heaps = [rng.randint(1000, 40000) for _ in range(rng.randint(3, 6))]
        t.append(fn(f"Random big game #{i + 1}", "winning_move", heaps, moves, hidden=True))
    t.append(fn("Nim: six heaps, lost", "winning_move", [1, 2, 4, 8, 16, 31], None, expected=None, hidden=True))
    return t
