import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
P2 = {"tag": "Part 2", "rtol": 1e-9, "atol": 1e-12}


def tests():
    rng = random.Random(3611)
    t = [
        fn("Symmetric", "attrition", 10, 1, 10, 1,
           expected={"quit": [1 / 11, 1 / 11], "win": [10 / 21, 10 / 21], "cost": 200 / 21}, **T),
        # q1 = c2/(V2 + c2) = 1/3, q2 = c1/(V1 + c1) = 1/9; r = 2/3 * 8/9 = 16/27
        fn("The keener player quits more often", "attrition", 8, 1, 2, 1,
           expected={"quit": [1 / 3, 1 / 9], "win": [2 / 11, 8 / 11], "cost": 32 / 11}, **T),
        fn("Cheap to fight", "attrition", 100, 0.01, 100, 0.01, **T),
        fn("Very unequal costs", "attrition", 5, 4, 5, 0.1, **T),
        fn("Prize barely worth it", "attrition", 1, 50, 2, 30, **T),
    ]
    for i in range(4):
        t.append(fn(f"Random contest #{i + 1}", "attrition", round(rng.uniform(1, 1000), 2), round(rng.uniform(0.1, 100), 2),
                    round(rng.uniform(1, 1000), 2), round(rng.uniform(0.1, 100), 2), hidden=True, **T))
    t += [
        fn("Part 2: deadline too close to fight", "deadline_attrition", 10, 1, 3,
           expected={"quit": [0, 0, 0], "value": 2, "cost": 6}, **P2),
        # W = 5, 4, 3, 2, 1 going back from the end, then W - c = 0 in round 2 (stay), and round 1 mixes at 1/11
        fn("Part 2: one fighting round, then stay", "deadline_attrition", 10, 1, 6,
           expected={"quit": [1 / 11, 0, 0, 0, 0, 0], "value": 0, "cost": 12 * (10 / 11) ** 2}, **P2),
        # staying is worth 5 - 7 = -2 if the rival stays: q = 2 / (10 + 2) = 1/6
        fn("Part 2: a single round", "deadline_attrition", 10, 7, 1, expected={"quit": [1 / 6], "value": 0, "cost": 14 * 25 / 36}, **P2),
        fn("Part 2: a transition round", "deadline_attrition", 9, 2, 5, **P2),
        fn("Part 2: long contest", "deadline_attrition", 50, 0.7, 400, **P2),
    ]
    for i in range(3):
        t.append(fn(f"Part 2: random deadline #{i + 1}", "deadline_attrition", round(rng.uniform(1, 100), 2),
                    round(rng.uniform(0.1, 10), 2), rng.randint(1, 2000), hidden=True, **P2))
    return t
