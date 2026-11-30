import random
from engine.spec import fn

P = 10 ** 9 + 7
F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(1504)
    t = [
        fn("3 x 2", "tilings_3xn", 2, 1000, expected=3),
        fn("3 x 4", "tilings_3xn", 4, 1000, expected=11),
        fn("3 x 8", "tilings_3xn", 8, 1000, expected=153),
        fn("3 x 7 has an odd number of cells", "tilings_3xn", 7, 1000, expected=0),
        fn("Empty board", "tilings_3xn", 0, 97, expected=1),
        fn("3 x 12, reduced mod 1000", "tilings_3xn", 12, 1000, expected=131),
        fn("2 x 3 with trominoes", "tilings_2xn_tromino", 3, 1000, expected=5),
        fn("2 x 5 with trominoes", "tilings_2xn_tromino", 5, 1000, expected=24),
        fn("2 x 1 with trominoes", "tilings_2xn_tromino", 1, 1000, expected=1),
        fn("2 x 0 with trominoes", "tilings_2xn_tromino", 0, 1000, expected=1),
        fn("3 x 10^18", "tilings_3xn", 10 ** 18, P),
    ]
    for i in range(2):
        t.append(fn(f"3 x n, random large #{i + 1}", "tilings_3xn", 2 * rng.randint(10 ** 6, 10 ** 17), P, hidden=True))
    t.append(fn("3 x n, odd and huge", "tilings_3xn", 10 ** 18 + 1, P, expected=0, hidden=True))
    t.append(fn("3 x 60, mod 2^61 - 1", "tilings_3xn", 60, (1 << 61) - 1, hidden=True))
    t.append(fn("3 x n, mod 2", "tilings_3xn", 123456, 2, hidden=True))
    for i in range(2):
        t.append(fn(f"Trominoes, random large #{i + 1}", "tilings_2xn_tromino", rng.randint(10 ** 9, 10 ** 18), P,
                    hidden=True))
    t.append(fn("Trominoes, 2 x 40, mod 2^61 - 1", "tilings_2xn_tromino", 40, (1 << 61) - 1, hidden=True))
    t.append(fn("Trominoes, small mod", "tilings_2xn_tromino", 10 ** 15 + 3, 1009, hidden=True))
    t += [
        fn("Follow-up: 4 x 2", "tilings_4xn", 2, 1000, expected=5, **F),
        fn("Follow-up: 4 x 4", "tilings_4xn", 4, 1000, expected=36, **F),
        fn("Follow-up: 4 x 1", "tilings_4xn", 1, 1000, expected=1, **F),
        fn("Follow-up: 4 x 3", "tilings_4xn", 3, 1000, expected=11, **F),
        fn("Follow-up: 4 x 10^18", "tilings_4xn", 10 ** 18, P, hidden=True, **F),
        fn("Follow-up: 4 x 50, mod 2^61 - 1", "tilings_4xn", 50, (1 << 61) - 1, hidden=True, **F),
        fn("Follow-up: random large", "tilings_4xn", rng.randint(10 ** 10, 10 ** 18), 998244353, hidden=True, **F),
    ]
    return t
