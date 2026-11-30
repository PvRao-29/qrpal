import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def tests():
    rng = random.Random(1510)
    t = [
        fn("Partitions of 4", "partitions", 4, expected=5),
        fn("Partitions of 10", "partitions", 10, expected=42),
        fn("Partitions of 100", "partitions", 100, expected=190569292),
        fn("Partitions of 0", "partitions", 0, expected=1),
        fn("Distinct parts of 6", "distinct_parts", 6, expected=4),
        fn("Distinct parts of 10", "distinct_parts", 10, expected=10),
        fn("Distinct parts of 0", "distinct_parts", 0, expected=1),
        fn("Odd parts of 6", "odd_parts", 6, expected=4),
        fn("Odd parts of 1", "odd_parts", 1, expected=1),
        fn("Odd parts of 2", "odd_parts", 2, expected=1),
        fn("Distinct parts of 100", "distinct_parts", 100, expected=444793),
    ]
    t.append(fn("Partitions of 200", "partitions", 200, expected=3972999029388, hidden=True))
    t.append(fn("Partitions, random n", "partitions", rng.randint(1000, 2500), hidden=True))
    t.append(fn("Partitions of 10,000", "partitions", 10 ** 4, hidden=True))
    t.append(fn("Distinct parts, random n", "distinct_parts", rng.randint(1000, 2500), hidden=True))
    t.append(fn("Distinct parts of 10,000", "distinct_parts", 10 ** 4, hidden=True))
    t.append(fn("Odd parts, random n", "odd_parts", rng.randint(1000, 2500), hidden=True))
    t.append(fn("Odd parts of 9,999", "odd_parts", 9999, hidden=True))
    t += [
        fn("Follow-up: ten into three", "distinct_parts_k", 10, 3, expected=4, **F),
        fn("Follow-up: the staircase itself", "distinct_parts_k", 6, 3, expected=1, **F),
        fn("Follow-up: too many parts", "distinct_parts_k", 5, 4, expected=0, **F),
        fn("Follow-up: one part", "distinct_parts_k", 9, 1, expected=1, **F),
        fn("Follow-up: two parts", "distinct_parts_k", 9, 2, expected=4, **F),     # 8+1, 7+2, 6+3, 5+4
        fn("Follow-up: zero parts", "distinct_parts_k", 0, 0, expected=1, **F),
    ]
    for i in range(2):
        n = rng.randint(200, 3000)
        t.append(fn(f"Follow-up: random #{i + 1}", "distinct_parts_k", n, rng.randint(2, 40), hidden=True, **F))
    t.append(fn("Follow-up: 10,000 into 60 parts", "distinct_parts_k", 10 ** 4, 60, hidden=True, **F))
    t.append(fn("Follow-up: 10,000 into 140 parts", "distinct_parts_k", 10 ** 4, 140, hidden=True, **F))
    return t
