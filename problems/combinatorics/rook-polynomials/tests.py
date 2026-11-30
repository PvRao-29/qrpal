import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def _random_board(rng, n, cols, cells):
    cs = rng.sample(range(n), cols)
    return sorted({(rng.randrange(n), rng.choice(cs)) for _ in range(cells)})


def tests():
    rng = random.Random(1520)
    t = [
        fn("The diagonal of three", "rook_numbers", [[0, 0], [1, 1], [2, 2]], expected=[1, 3, 3, 1]),
        fn("A 2 x 2 block", "rook_numbers", [[0, 0], [0, 1], [1, 0], [1, 1]], expected=[1, 4, 2]),
        fn("Empty board", "rook_numbers", [], expected=[1]),
        fn("One column", "rook_numbers", [[0, 3], [1, 3], [5, 3]], expected=[1, 3]),
        fn("Duplicates count once", "rook_numbers", [[1, 2], [1, 2], [2, 1]], expected=[1, 2, 1]),
        fn("Derangements of three", "avoiding_permutations", 3, [[0, 0], [1, 1], [2, 2]], expected=2),
        fn("Derangements of eight", "avoiding_permutations", 8, [[i, i] for i in range(8)], expected=14833),
        fn("Nothing forbidden", "avoiding_permutations", 4, [], expected=24),
        fn("A whole row forbidden", "avoiding_permutations", 3, [[1, 0], [1, 1], [1, 2]], expected=0),
        fn("A staircase", "avoiding_permutations", 4, [[0, 0], [0, 1], [1, 1], [1, 2], [2, 2], [2, 3], [3, 3]]),
    ]
    for i in range(2):
        board = _random_board(rng, 9, 6, 18)
        t.append(fn(f"Random board #{i + 1}", "rook_numbers", [list(c) for c in board], hidden=True))
    board = _random_board(rng, 60, 14, 50)
    t.append(fn("A board with 14 columns", "rook_numbers", [list(c) for c in board], hidden=True))
    board = _random_board(rng, 10, 8, 25)
    t.append(fn("Random 10 x 10 restriction", "avoiding_permutations", 10, [list(c) for c in board], hidden=True))
    board = _random_board(rng, 14, 12, 40)
    t.append(fn("Random 14 x 14 restriction", "avoiding_permutations", 14, [list(c) for c in board], hidden=True))
    board = _random_board(rng, 200, 16, 64)
    t.append(fn("200 desks, a small forbidden board", "avoiding_permutations", 200, [list(c) for c in board],
                hidden=True))
    t += [
        fn("Follow-up: three couples", "menage", 3, expected=1, **F),
        fn("Follow-up: four couples", "menage", 4, expected=2, **F),
        fn("Follow-up: six couples", "menage", 6, expected=80, **F),
        fn("Follow-up: one couple", "menage", 1, expected=0, **F),
        fn("Follow-up: two couples", "menage", 2, expected=0, **F),
        fn("Follow-up: ten couples", "menage", 10, **F),
        fn("Follow-up: random", "menage", rng.randint(20, 200), hidden=True, **F),
        fn("Follow-up: a thousand couples", "menage", 1000, hidden=True, **F),
    ]
    return t
