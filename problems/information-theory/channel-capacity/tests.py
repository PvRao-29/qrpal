import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
C = {"rtol": 1e-9, "atol": 1e-9, "tag": "Part 2"}


def _channel(rng, nx, ny, zero=0.2):
    W = []
    for _ in range(nx):
        r = [0.0 if rng.random() < zero else rng.uniform(0.05, 1) for _ in range(ny)]
        if sum(r) == 0:
            r[rng.randrange(ny)] = 1.0
        r = [round(v / sum(r), 6) for v in r]
        k = max(range(ny), key=lambda j: r[j])
        r[k] = round(1 - sum(r[:k]) - sum(r[k + 1:]), 6)
        W.append(r)
    return W


def _circulant(row):
    n = len(row)
    return [[row[(j - i) % n] for j in range(n)] for i in range(n)]


def tests():
    rng = random.Random(3506)
    Z = [[1.0, 0.0], [0.5, 0.5]]
    t = [
        fn("Noiseless binary channel", "bsc_capacity", 0.0, expected=1.0, **T),
        fn("Pure noise", "bsc_capacity", 0.5, expected=0.0, **T),
        fn("Every bit flipped", "bsc_capacity", 1.0, expected=1.0, **T),
        # H2(1/4) = 2 - (3/4) log2 3
        fn("Crossover 1/4", "bsc_capacity", 0.25, expected=0.75 * math.log2(3) - 1, **T),
        fn("Crossover 0.11", "bsc_capacity", 0.11, **T),
        fn("BSC with a uniform input", "input_information", [0.5, 0.5], [[0.75, 0.25], [0.25, 0.75]],
           expected=0.75 * math.log2(3) - 1, **T),
        fn("BSC with a skewed input", "input_information", [0.9, 0.1], [[0.75, 0.25], [0.25, 0.75]], **T),
        fn("Z channel, uniform input", "input_information", [0.5, 0.5], Z, **T),
        fn("An input that is never sent", "input_information", [0.0, 1.0, 0.0], [[1.0, 0.0], [0.3, 0.7], [0.0, 1.0]],
           expected=0.0, **T),
        fn("Crossover 1e-12", "bsc_capacity", 1e-12, hidden=True, **T),
        fn("Crossover just above 1/2", "bsc_capacity", 0.5 + 1e-6, hidden=True, **T),
        fn("Random crossover", "bsc_capacity", round(rng.uniform(0, 1), 6), hidden=True, **T),
        fn("Random channel and input", "input_information", [0.2, 0.3, 0.5], _channel(rng, 3, 4), hidden=True, **T),
    ]
    t += [
        fn("Part 2: the BSC as a matrix", "channel_capacity", [[0.89, 0.11], [0.11, 0.89]], **C),
        # the Z channel with p = 1/2 has capacity log2(5/4), attained at P(X = 1) = 2/5
        fn("Part 2: Z channel", "channel_capacity", Z, expected=math.log2(1.25), **C),
        fn("Part 2: erasure channel, 30% erased", "channel_capacity", [[0.7, 0.3, 0.0], [0.0, 0.3, 0.7]],
           expected=0.7, **C),
        fn("Part 2: three noiseless symbols", "channel_capacity", [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
           expected=math.log2(3), **C),
        fn("Part 2: all inputs look the same", "channel_capacity", [[0.2, 0.8], [0.2, 0.8], [0.2, 0.8]],
           expected=0.0, **C),
        fn("Part 2: one input", "channel_capacity", [[0.1, 0.6, 0.3]], expected=0.0, **C),
        fn("Part 2: an input worth never sending", "channel_capacity", [[1.0, 0.0], [0.0, 1.0], [0.5, 0.5]],
           expected=1.0, **C),
        fn("Part 2: asymmetric 2 x 3", "channel_capacity", [[0.6, 0.3, 0.1], [0.1, 0.2, 0.7]], **C),
    ]
    for i, (nx, ny) in enumerate([(2, 4), (2, 6), (3, 3), (3, 5), (3, 2)]):
        t.append(fn(f"Part 2: random {nx} x {ny} channel", "channel_capacity", _channel(rng, nx, ny), hidden=True,
                    **C))
    t.append(fn("Part 2: noisy typewriter on 6 letters", "channel_capacity",
                _circulant([0.5, 0.5, 0.0, 0.0, 0.0, 0.0]), hidden=True, **C))
    t.append(fn("Part 2: symmetric 5 x 5", "channel_capacity", _circulant([0.6, 0.2, 0.1, 0.05, 0.05]),
                hidden=True, **C))
    t.append(fn("Part 2: Z channel, 90% of ones lost", "channel_capacity", [[1.0, 0.0], [0.9, 0.1]], hidden=True,
                **C))
    return t
