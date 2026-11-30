import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
F = {"tag": "Follow-up"}


def _h2(p):
    return -p * math.log2(p) - (1 - p) * math.log2(1 - p)


def _table(rng, nx, ny, sparsity=0.0):
    return [[0 if rng.random() < sparsity else rng.randint(1, 50) for _ in range(ny)] for _ in range(nx)]


def _beliefs(rng, J, noise):
    nx, ny = len(J), len(J[0])
    out = []
    for y in range(ny):
        col = [J[x][y] + 0.5 for x in range(nx)]
        col = [c * math.exp(rng.gauss(0, noise)) for c in col]
        out.append([round(c / sum(col), 6) for c in col])
    return out


def tests():
    rng = random.Random(3505)
    BSC = [[3, 1], [1, 3]]                     # the tip names the winner 3 times out of 4
    t = [
        fn("Independent signal", "mutual_information_bits", [[1, 2], [2, 4]], expected=0.0, **T),
        fn("The signal names the winner", "mutual_information_bits", [[1, 0], [0, 1]], expected=1.0, **T),
        fn("Right three times out of four", "mutual_information_bits", BSC, expected=1 - _h2(0.75), **T),
        fn("Three horses, two signals", "mutual_information_bits", [[4, 1], [2, 2], [1, 5]], **T),
        fn("A signal value that never occurs", "mutual_information_bits", [[2, 0, 1], [1, 0, 3]], **T),
        fn("Gain from a perfect tip at 2-for-1", "side_info_gain", [[1, 0], [0, 1]], [2.0, 2.0], expected=1.0, **T),
        fn("Gain from a 75% tip", "side_info_gain", BSC, [2.0, 2.0], expected=1 - _h2(0.75), **T),
        fn("Gain from a 75% tip at skewed odds", "side_info_gain", BSC, [1.3, 6.0], expected=1 - _h2(0.75), **T),
        fn("Gain from a useless tip", "side_info_gain", [[1, 2], [2, 4]], [3.0, 1.5], expected=0.0, **T),
        fn("Gain with a horse that never wins", "side_info_gain", [[4, 1], [0, 0], [1, 5]], [2.0, 9.0, 2.5], **T),
    ]
    for i, (nx, ny, sp) in enumerate([(4, 3, 0.0), (6, 5, 0.3), (8, 8, 0.5)]):
        J = _table(rng, nx, ny, sp)
        J[0][0] += 1
        odds = [round(rng.uniform(1.2, 12), 2) for _ in range(nx)]
        t.append(fn(f"Random table #{i + 1}: information", "mutual_information_bits", J, hidden=True, **T))
        t.append(fn(f"Random table #{i + 1}: gain", "side_info_gain", J, odds, hidden=True, **T))
    a, b = [0.2, 0.5, 0.3], [0.6, 0.4]
    near = [[round(ai * bj * 1e6) + (7 if (x, y) == (0, 0) else 0) for y, bj in enumerate(b)] for x, ai in enumerate(a)]
    t.append(fn("Almost independent", "mutual_information_bits", near, hidden=True, **T))

    J3 = [[4, 1], [2, 2], [1, 5]]
    cond = [[4 / 7, 2 / 7, 1 / 7], [1 / 8, 2 / 8, 5 / 8]]
    t += [
        fn("Follow-up: believing the true conditionals", "misinformed_gain", J3, [2.0, 3.0, 4.0], cond, **F, **T),
        # ignoring the signal and betting the marginal (5/15, 4/15, 6/15) gains nothing
        fn("Follow-up: ignoring the signal", "misinformed_gain", J3, [2.0, 3.0, 4.0],
           [[1 / 3, 4 / 15, 2 / 5], [1 / 3, 4 / 15, 2 / 5]], expected=0.0, **F, **T),
        fn("Follow-up: an overconfident tip", "misinformed_gain", BSC, [2.0, 2.0], [[0.99, 0.01], [0.01, 0.99]],
           **F, **T),
        fn("Follow-up: a tip read backwards", "misinformed_gain", BSC, [2.0, 2.0], [[0.25, 0.75], [0.75, 0.25]],
           **F, **T),
        fn("Follow-up: ruled out a horse that can win", "misinformed_gain", BSC, [2.0, 2.0], [[1.0, 0.0], [0.0, 1.0]],
           expected=None, **F),
    ]
    for i, (nx, ny, noise) in enumerate([(3, 3, 0.2), (5, 4, 0.6), (7, 6, 1.0)]):
        J = _table(rng, nx, ny, 0.2)
        J[0][0] += 1
        odds = [round(rng.uniform(1.2, 12), 2) for _ in range(nx)]
        t.append(fn(f"Follow-up: random beliefs #{i + 1}", "misinformed_gain", J, odds, _beliefs(rng, J, noise),
                    hidden=True, **F, **T))
    return t
