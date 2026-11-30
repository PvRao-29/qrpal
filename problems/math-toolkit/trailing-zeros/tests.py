import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(111)
    t = [
        fn("Zero factorial", "trailing_zeros", 0, expected=0),
        fn("Just below five", "trailing_zeros", 4, expected=0),
        fn("Five", "trailing_zeros", 5, expected=1),
        fn("Ten", "trailing_zeros", 10, expected=2),
        fn("Twenty-four", "trailing_zeros", 24, expected=4),
        fn("Twenty-five adds two", "trailing_zeros", 25, expected=6),
        fn("One hundred", "trailing_zeros", 100, expected=24),
        fn("One thousand", "trailing_zeros", 1000, expected=249),
    ]
    for i in range(3):
        t.append(fn(f"Random n #{i + 1}", "trailing_zeros", rng.randint(200, 10 ** 6), hidden=True))
    t.append(fn("A power of five", "trailing_zeros", 5 ** 20, hidden=True))
    t.append(fn("Just below a power of five", "trailing_zeros", 5 ** 20 - 1, hidden=True))
    t.append(fn("The largest n", "trailing_zeros", 10 ** 18, expected=249999999999999995, hidden=True))

    t += [
        fn("Follow-up: base ten again", "trailing_zeros_base", 100, 10, expected=24, **F),
        fn("Follow-up: binary", "trailing_zeros_base", 5, 2, expected=3, **F),
        fn("Follow-up: hexadecimal", "trailing_zeros_base", 100, 16, expected=24, **F),
        fn("Follow-up: base twelve, small", "trailing_zeros_base", 8, 12, expected=2, **F),
        fn("Follow-up: base twelve, a tie", "trailing_zeros_base", 100, 12, expected=48, **F),
        fn("Follow-up: the small prime binds", "trailing_zeros_base", 20, 5120, expected=1, **F),
        fn("Follow-up: a prime base larger than n", "trailing_zeros_base", 10, 13, expected=0, **F),
        fn("Follow-up: a prime base", "trailing_zeros_base", 100, 7, expected=16, **F),
    ]
    for i in range(3):
        t.append(fn(f"Follow-up: random n and base #{i + 1}", "trailing_zeros_base", rng.randint(50, 10 ** 9),
                    rng.randint(2, 5000), hidden=True, **F))
    t.append(fn("Follow-up: a high prime power", "trailing_zeros_base", 10 ** 15, 2 ** 29, hidden=True, **F))
    t.append(fn("Follow-up: a large prime base", "trailing_zeros_base", 10 ** 18, 999999937, hidden=True, **F))
    t.append(fn("Follow-up: many prime factors", "trailing_zeros_base", 10 ** 12, 223092870, hidden=True, **F))
    return t
