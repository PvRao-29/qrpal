import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up", "float": True}

WEATHER = [[0.9, 0.1], [0.5, 0.5]]
TRIANGLE = [[1 / 6, 1 / 2, 1 / 3], [1 / 3, 1 / 6, 1 / 2], [1 / 2, 1 / 3, 1 / 6]]   # clockwise 1/2, back 1/3, stay 1/6
CYCLE4 = [[0, 0.5, 0, 0.5], [0.5, 0, 0.5, 0], [0, 0.5, 0, 0.5], [0.5, 0, 0.5, 0]]   # periodic: parity is fixed
ABSORB = [[0.5, 0.25, 0.25, 0], [0, 1 / 3, 1 / 3, 1 / 3], [0.2, 0, 0.4, 0.4], [0, 0, 0, 1]]


def _chain(rng, m, sparse=False):
    rows = []
    for _ in range(m):
        w = [rng.randint(1, 9) if (not sparse or rng.random() < 0.4) else 0 for _ in range(m)]
        if not any(w):
            w[rng.randrange(m)] = 1
        s = sum(w)
        rows.append([x / s for x in w])
    return rows


def tests():
    rng = random.Random(2024)
    t = [
        fn("Weather: one step from a sunny day", "step", WEATHER, [1.0, 0.0], expected=[0.9, 0.1], **T),
        fn("Weather: the second step", "step", WEATHER, [0.9, 0.1], expected=[0.86, 0.14], **T),
        fn("Weather: rain two days after sun", "n_step", WEATHER, 0, 1, 2, expected=0.14, **T),
        fn("Zero steps: still at the start", "n_step", WEATHER, 1, 1, 0, expected=1.0, **T),
        fn("Triangle walk, a mixed start", "step", TRIANGLE, [0.5, 0.25, 0.25], expected=[7 / 24, 3 / 8, 1 / 3], **T),
        fn("Triangle walk, five steps", "n_step", TRIANGLE, 0, 2, 5, expected=287 / 864, **T),
        fn("4-cycle: wrong parity is impossible", "n_step", CYCLE4, 0, 1, 6, expected=0.0, **T),
    ]
    for k in range(2):
        m = rng.randint(4, 12)
        t.append(fn(f"Random chain #{k + 1}", "n_step", _chain(rng, m, sparse=k == 1), rng.randrange(m), rng.randrange(m),
                    rng.randint(20, 500), hidden=True, **T))
    t += [
        fn("Absorbed within ten steps", "n_step", ABSORB, 0, 3, 10, expected=18005787708463 / 19683000000000, hidden=True, **T),
        fn("Follow-up: the weather chain, two days", "two_state_n_step", 0.1, 0.5, 2,
           expected=[[0.86, 0.14], [0.7, 0.3]], **F),
        fn("Follow-up: negative eigenvalue, three steps", "two_state_n_step", 0.9, 0.8, 3,
           expected=[[0.289, 0.711], [0.632, 0.368]], **F),
        fn("Follow-up: always flips, odd n", "two_state_n_step", 1.0, 1.0, 7, expected=[[0.0, 1.0], [1.0, 0.0]], **F),
        fn("Follow-up: state 0 never leaves", "two_state_n_step", 0.0, 0.4, 7,
           expected=[[1.0, 0.0], [1 - 0.6 ** 7, 0.6 ** 7]], hidden=True, **F),
    ]
    a, b = round(rng.uniform(0.0, 1.0), 3), round(rng.uniform(0.0, 1.0), 3)
    t.append(fn("Follow-up: random chain", "two_state_n_step", a, b, rng.randint(2, 12), hidden=True, **F))
    # huge n last: a solution that loops n times runs out of time here and only here
    t += [
        fn("Follow-up: a billion steps, long run", "two_state_n_step", 0.3, 0.2, 10 ** 9,
           expected=[[0.4, 0.6], [0.4, 0.6]], **F),
        fn("Follow-up: nothing moves", "two_state_n_step", 0.0, 0.0, 10 ** 9, expected=[[1.0, 0.0], [0.0, 1.0]], hidden=True, **F),
        fn("Follow-up: flips, a billion and one steps", "two_state_n_step", 1.0, 1.0, 10 ** 9 + 1,
           expected=[[0.0, 1.0], [1.0, 0.0]], hidden=True, **F),
        # pinned from 60-digit powers of the exact matrix
        fn("Follow-up: slow chain, still remembering at 10^9", "two_state_n_step", 3e-10, 5e-10, 10 ** 9,
           expected=[[0.7934983614900386, 0.20650163850996137], [0.3441693975166023, 0.6558306024833976]], hidden=True, **F),
        fn("Follow-up: nearly periodic, odd n", "two_state_n_step", 0.9999999998, 0.9999999997, 10 ** 9 + 1,
           expected=[[0.19673468283920356, 0.8032653171607964], [0.8032653170804699, 0.19673468291953009]], hidden=True, **F),
    ]
    return t
