import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}


def _vec(rng, n, lo=-9.0, hi=9.0):
    return [round(rng.uniform(lo, hi), 2) for _ in range(n)]


def tests():
    rng = random.Random(2024)
    F = {"tag": "Follow-up"}
    t = [
        fn("Dot product", "dot", [1, 2, 3], [4, 5, 6], expected=32, **T),
        fn("Perpendicular vectors have dot product 0", "dot", [1, 2], [-2, 1], expected=0, **T),
        fn("A 3-4-5 triangle", "norm", [3, 4], expected=5.0, **T),
        fn("The zero vector has length 0", "norm", [0, 0, 0], expected=0.0, **T),
        fn("45 degrees", "cosine", [1, 0], [1, 1], expected=1 / math.sqrt(2), **T),
        fn("Perpendicular", "cosine", [1, 2], [-2, 1], expected=0.0, **T),
        fn("Opposite directions", "cosine", [1, 2], [-2, -4], expected=-1.0, **T),
        fn("Length does not matter", "cosine", [3, 4], [30, 40], expected=1.0, **T),
        fn("Zero vector: no angle", "cosine", [1, 2], [0, 0], expected=None),
        fn("Follow-up: a is not a unit vector", "project_onto", [3, 1], [2, 2], expected=[2.0, 2.0], **F, **T),
        fn("Follow-up: what is left is perpendicular to a", "orthogonal_part", [3, 1], [2, 2], expected=[1.0, -1.0], **F, **T),
        fn("Follow-up: onto the vector of ones", "project_onto", [1, 2, 6], [1, 1, 1], expected=[3.0, 3.0, 3.0], **F, **T),
        fn("Follow-up: demeaning", "orthogonal_part", [1, 2, 6], [1, 1, 1], expected=[-2.0, -1.0, 3.0], **F, **T),
        fn("Follow-up: y already on the line", "orthogonal_part", [-2, -4], [1, 2], expected=[0.0, 0.0], **F, **T),
        fn("Follow-up: no line through the zero vector", "project_onto", [3, 4], [0, 0], expected=None, **F),
    ]
    t.append(fn("Random vectors, n = 7: dot", "dot", _vec(rng, 7), _vec(rng, 7), hidden=True, **T))
    t.append(fn("Random vectors, n = 30: norm", "norm", _vec(rng, 30), hidden=True, **T))
    for n in (5, 30):
        t.append(fn(f"Random vectors, n = {n}: cosine", "cosine", _vec(rng, n), _vec(rng, n), hidden=True, **T))
    t.append(fn("Three dimensions", "cosine", [1, 2, 3], [3, 2, 1], expected=10 / 14, hidden=True, **T))
    t.append(fn("One entry each, opposite signs", "cosine", [3], [-2], expected=-1.0, hidden=True, **T))
    t.append(fn("Zero vector first, n = 12", "cosine", [0] * 12, _vec(rng, 12), expected=None, hidden=True))
    for n in (4, 40):
        t.append(fn(f"Follow-up: random projection, n = {n}", "project_onto", _vec(rng, n), _vec(rng, n), hidden=True, **F, **T))
        t.append(fn(f"Follow-up: random orthogonal part, n = {n}", "orthogonal_part", _vec(rng, n), _vec(rng, n), hidden=True, **F, **T))
    t.append(fn("Follow-up: zero a, n = 9", "orthogonal_part", _vec(rng, 9), [0] * 9, expected=None, hidden=True, **F))
    return t
