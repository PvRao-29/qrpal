import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(1512)
    t = [
        fn("Cube, one colour", "cube_faces", 1, expected=1),
        fn("Cube, two colours", "cube_faces", 2, expected=10),
        fn("Cube, three colours", "cube_faces", 3, expected=57),
        fn("Cube, six colours", "cube_faces", 6),
        fn("2 x 2 board, rotations", "grid_rotations", 2, 2, expected=6),
        fn("3 x 3 board, rotations", "grid_rotations", 3, 2, expected=140),
        fn("3 x 3 board, all symmetries", "grid_symmetries", 3, 2, expected=102),
        fn("2 x 2 board, all symmetries", "grid_symmetries", 2, 2, expected=6),
        fn("1 x 1 board", "grid_symmetries", 1, 7, expected=7),
        fn("4 x 4 board, three colours", "grid_rotations", 4, 3),
    ]
    t.append(fn("Cube, a billion colours", "cube_faces", 10 ** 9, hidden=True))
    t.append(fn("Cube, random colours", "cube_faces", rng.randint(100, 10 ** 6), hidden=True))
    for i in range(2):
        n = rng.randint(5, 30)
        t.append(fn(f"Random board, rotations #{i + 1}", "grid_rotations", n, rng.randint(2, 20), hidden=True))
        n = rng.randint(5, 30)
        t.append(fn(f"Random board, all symmetries #{i + 1}", "grid_symmetries", n, rng.randint(2, 20), hidden=True))
    t.append(fn("Odd board, all symmetries", "grid_symmetries", 51, 30, hidden=True))
    t.append(fn("60 x 60 board, two colours", "grid_symmetries", 60, 2, hidden=True))
    t.append(fn("Even board, many colours", "grid_rotations", 8, 10 ** 6, hidden=True))
    t += [
        fn("Follow-up: three and three", "cube_faces_counts", [3, 3], expected=2, **F),
        fn("Follow-up: two of each of three", "cube_faces_counts", [2, 2, 2], expected=6, **F),
        fn("Follow-up: six colours", "cube_faces_counts", [1, 1, 1, 1, 1, 1], expected=30, **F),
        fn("Follow-up: one odd face", "cube_faces_counts", [5, 1], expected=1, **F),
        fn("Follow-up: two odd faces", "cube_faces_counts", [4, 2], expected=2, **F),     # adjacent or opposite
        fn("Follow-up: does not add up", "cube_faces_counts", [3, 2], expected=0, **F),
        fn("Follow-up: 3, 2, 1", "cube_faces_counts", [3, 2, 1], hidden=True, **F),
        fn("Follow-up: 2, 2, 1, 1", "cube_faces_counts", [2, 2, 1, 1], hidden=True, **F),
        fn("Follow-up: with unused colours", "cube_faces_counts", [0, 4, 0, 1, 1], hidden=True, **F),
        fn("Follow-up: 3, 1, 1, 1", "cube_faces_counts", [3, 1, 1, 1], hidden=True, **F),
    ]
    return t
