import math
import random
from engine.spec import fn

C = {"rtol": 1e-6, "atol": 0.0}
A = {"rtol": 1e-8, "atol": 0.0}
H = {"rtol": 1e-9, "atol": 0.0}
F = {"tag": "Follow-up"}


def _vander(xs, deg):
    return [[x ** k for k in range(deg + 1)] for x in xs]


def tests():
    rng = random.Random(513)
    c30, s30 = math.cos(math.pi / 6), math.sin(math.pi / 6)
    t = [
        fn("A diagonal matrix", "cond2", [[3.0, 0.0], [0.0, 1.0]], expected=3.0, **C),
        fn("A rotation", "cond2", [[c30, -s30], [s30, c30]], expected=1.0, **C),
        fn("Tall, orthonormal columns", "cond2", [[1.0, 0.0], [0.0, 1.0], [0.0, 0.0]], expected=1.0, **C),
        fn("Badly scaled columns", "cond2", [[1.0, 0.0], [0.0, 1e-8]], expected=1e8, **C),
        # nearly collinear columns: kappa ~ 4e8, so the eigenvalues of A^T A (kappa^2 ~ 1.6e17) are hopeless
        fn("Nearly collinear columns", "cond2", [[1.0, 1.0], [1.0, 1.0 + 1e-8]], **C),
        fn("Polynomial regression design, degree 7", "cond2", _vander([i / 9 for i in range(10)], 7), **C),
        fn("Amplification: identity", "amplification", [[1.0, 0.0], [0.0, 1.0]], [1.0, 2.0], [0.1, 0.0],
           expected=1.0, **A),
        # x = (1, 0), dx = (0, 1e-4): the perturbation hits the small singular value head on
        fn("Amplification: the worst direction", "amplification", [[1.0, 0.0], [0.0, 1e-6]], [1.0, 0.0], [0.0, 1e-10],
           expected=1e6, **A),
        fn("Amplification: a tiny perturbation", "amplification", [[2.0, 1.0], [1.0, 3.0]], [1.0, 1.0], [1e-14, -2e-14], **A),
    ]
    for i in range(2):
        n = rng.randint(3, 5)
        t.append(fn(f"Hidden: random square #{i + 1}", "cond2", [[round(rng.uniform(-1, 1), 4) for _ in range(n)] for _ in range(n)],
                    hidden=True, **C))
    t += [
        fn("Hidden: tall regression design", "cond2", _vander([i / 19 for i in range(20)], 6), hidden=True, **C),
        fn("Hidden: Hilbert 6 in floats", "cond2", [[1 / (i + j + 1) for j in range(6)] for i in range(6)], hidden=True, **C),
        fn("Hidden: two near-duplicate signals", "cond2",
           [[1.0, 1.0 + 1e-9 * k * (-1) ** k, round(rng.uniform(-1, 1), 3)] for k in range(1, 9)], hidden=True, **C),
        fn("Hidden: rank-one plus a whisper", "cond2", [[1.0, 2.0, 3.0], [2.0, 4.0, 6.0 + 1e-7], [3.0, 6.0 - 1e-7, 9.0]],
           hidden=True, **C),
        fn("Hidden: one by one", "cond2", [[-4.0]], hidden=True, **C),
    ]
    for i in range(2):
        n = rng.randint(2, 5)
        M = [[round(rng.uniform(-1, 1), 3) for _ in range(n)] for _ in range(n)]
        b = [round(rng.uniform(-1, 1), 3) for _ in range(n)]
        db = [rng.uniform(-1, 1) * 10 ** rng.randint(-14, -6) for _ in range(n)]
        t.append(fn(f"Hidden: random amplification #{i + 1}", "amplification", M, b, db, hidden=True, **A))
    t.append(fn("Hidden: amplification on a Vandermonde system", "amplification", _vander([0.0, 0.25, 0.5, 0.75, 1.0], 4),
                [1.0, 1.0, 1.0, 1.0, 1.0], [1e-12, -1e-12, 1e-12, -1e-12, 1e-12], hidden=True, **A))

    t += [
        fn("Follow-up: Hilbert 1", "hilbert_cond", 1, expected=1.0, **H, **F),
        # eigenvalues (4 +- sqrt 13) / 6
        fn("Follow-up: Hilbert 2", "hilbert_cond", 2, expected=(4 + math.sqrt(13)) / (4 - math.sqrt(13)), **H, **F),
        fn("Follow-up: Hilbert 3", "hilbert_cond", 3, **H, **F),
        fn("Follow-up: Hilbert 5", "hilbert_cond", 5, **H, **F),
        fn("Follow-up: hidden Hilbert 8", "hilbert_cond", 8, hidden=True, **H, **F),
        fn("Follow-up: hidden Hilbert 10", "hilbert_cond", 10, hidden=True, **H, **F),
        fn("Follow-up: hidden Hilbert 12", "hilbert_cond", 12, hidden=True, **H, **F),
    ]
    return t
