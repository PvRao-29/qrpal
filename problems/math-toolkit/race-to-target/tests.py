import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(104)
    t = [
        fn("Target within reach", "first_player_wins", 3, 3, expected=True),
        fn("One past reach", "first_player_wins", 4, 3, expected=False),
        fn("Race to 50", "first_player_wins", 50, 10, expected=True),
        fn("Race to 55", "first_player_wins", 55, 10, expected=False),
        fn("Steps of one only, odd target", "first_player_wins", 7, 1, expected=True),
        fn("Steps of one only, even target", "first_player_wins", 8, 1, expected=False),
        fn("Opening move: target within reach", "winning_first_move", 3, 3, expected=3),
        fn("Opening move: one past reach", "winning_first_move", 4, 3, expected=None),
        fn("Opening move: race to 50", "winning_first_move", 50, 10, expected=6),
        fn("Opening move: race to 100", "winning_first_move", 100, 10, expected=1),
        fn("Opening move: race to 21 with 1..3", "winning_first_move", 21, 3, expected=1),
    ]
    for i in range(3):
        m = rng.randint(2, 30)
        t.append(fn(f"Random game #{i + 1}", "first_player_wins", rng.randint(m + 2, 5000), m, hidden=True))
    for i in range(3):
        m = rng.randint(2, 30)
        t.append(fn(f"Random opening move #{i + 1}", "winning_first_move", rng.randint(m + 2, 5000), m, hidden=True))
    t.append(fn("A lost game, large", "winning_first_move", 91 * 10 ** 12, 90, hidden=True))
    t.append(fn("A huge target", "winning_first_move", 10 ** 15 - 3, 10 ** 6, hidden=True))
    t.append(fn("A huge target, who wins", "first_player_wins", 10 ** 15, 999, hidden=True))

    t += [
        fn("Follow-up: two winning moves", "winning_moves", 10, [1, 3, 4], expected=[1, 3], **F),
        fn("Follow-up: a lost position", "winning_moves", 7, [1, 3, 4], expected=[], **F),
        fn("Follow-up: no step of one", "winning_moves", 4, [2, 3], expected=[3], **F),
        fn("Follow-up: steps given out of order", "winning_moves", 6, [4, 1, 3], expected=[4], **F),
        fn("Follow-up: same as part 1", "winning_moves", 50, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], expected=[6], **F),
        fn("Follow-up: every step is too big", "winning_moves", 3, [5, 7], expected=[], **F),
        fn("Follow-up: one step that fits", "winning_moves", 5, [5, 7], expected=[5], **F),
    ]
    for i in range(4):
        steps = rng.sample(range(1, 40), rng.randint(2, 6))
        t.append(fn(f"Follow-up: random step set #{i + 1}", "winning_moves", rng.randint(50, 3000), steps,
                    hidden=True, **F))
    t.append(fn("Follow-up: long game", "winning_moves", 20000, [2, 5, 11, 12, 37, 64], hidden=True, **F))
    return t
