import os
import random
import runpy
from fractions import Fraction
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-9}
P2 = {"tag": "Part 2", "rtol": 1e-9, "atol": 1e-9}
C, A, B = [3, 5], [[1, 0], [0, 2], [3, 2]], [4, 12, 18]


def _oracle():
    return runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "verify.py"))


def _nondegenerate(A, b, z):
    m, n = len(A), len(z)
    tight = sum(sum(Fraction(A[i][j]) * z[j] for j in range(n)) == b[i] for i in range(m)) + sum(v == 0 for v in z)
    return tight == n


def tests():
    rng = random.Random(3606)
    o = _oracle()
    t = [
        fn("Two products, three resources", "lp_max", C, A, B, expected=36.0, **T),
        fn("Unbounded", "lp_max", [1, 1], [[1, -1]], [1], expected=None, **T),
        fn("Negative prices: do nothing", "lp_max", [-1, -2], [[1, 1]], [5], expected=0.0, **T),
        fn("A zero resource", "lp_max", [2, 1], [[1, 1], [1, 0]], [4, 0], expected=4.0, **T),
        fn("One variable", "lp_max", [4], [[2], [3]], [7, 9], expected=12.0, **T),
        fn("Unbounded in one direction only", "lp_max", [0, 1], [[1, 0], [1, -1]], [3, 2], expected=None, **T),
        fn("Fractional optimum", "lp_max", [1, 1], [[3, 1], [1, 3]], [5, 5], expected=2.5, **T),
    ]
    for i in range(5):
        m, n = rng.randint(2, 5), rng.randint(2, 5)
        Ar = [[rng.choice([rng.randint(0, 9), round(rng.uniform(-2, 9), 1)]) for _ in range(n)] for _ in range(m)]
        br = [rng.randint(1, 30) for _ in range(m)]
        cr = [rng.randint(-2, 9) for _ in range(n)]
        t.append(fn(f"Random LP #{i + 1}", "lp_max", cr, Ar, br, hidden=True, **T))
    t += [
        fn("Part 2: the optimum", "dual_certificate", C, A, B, [2, 6], expected=[0.0, 1.5, 1.0], **P2),
        fn("Part 2: another vertex", "dual_certificate", C, A, B, [4, 3], expected=None, **P2),
        fn("Part 2: the origin", "dual_certificate", C, A, B, [0, 0], expected=None, **P2),
        fn("Part 2: infeasible", "dual_certificate", C, A, B, [4, 6], expected=None, **P2),
        fn("Part 2: the origin is optimal when prices are negative", "dual_certificate", [-1, -2], [[1, 1]], [5], [0, 0],
           expected=[0.0], **P2),
        # x = (5/4, 5/4): both rows tight, y solves 3y0 + y1 = 1, y0 + 3y1 = 1
        fn("Part 2: fractional vertex", "dual_certificate", [1, 1], [[3, 1], [1, 3]], [5, 5], [1.25, 1.25],
           expected=[0.25, 0.25], **P2),
        fn("Part 2: tight rows, but the wrong vertex", "dual_certificate", [1, 4], [[3, 1], [1, 3]], [5, 5], [1.25, 1.25],
           expected=None, **P2),
    ]
    k = 0
    while k < 6:
        m, n = rng.randint(2, 5), rng.randint(2, 4)
        Ar = [[rng.randint(0, 9) for _ in range(n)] for _ in range(m)]
        br = [rng.randint(5, 40) for _ in range(m)]
        cr = [rng.randint(1, 9) for _ in range(n)]
        verts = sorted(o["_primal"](cr, Ar, br), key=lambda z: -sum(ci * v for ci, v in zip(cr, z)))
        if not verts or not o["_dual"](cr, Ar, br):
            continue
        best = max(sum(ci * v for ci, v in zip(cr, z)) for z in verts)
        top = [z for z in verts if sum(ci * v for ci, v in zip(cr, z)) == best]
        if len(top) != 1 or not _nondegenerate(Ar, br, top[0]):
            continue
        others = [z for z in verts[1:] if _nondegenerate(Ar, br, z)]
        pick = top[0] if k % 2 == 0 or not others else rng.choice(others)
        k += 1
        t.append(fn(f"Part 2: random vertex #{k}", "dual_certificate", cr, Ar, br, [float(v) for v in pick], hidden=True, **P2))
    return t
