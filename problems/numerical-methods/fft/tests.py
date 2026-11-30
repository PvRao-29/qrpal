import math
import random
from engine.spec import fn

F = {"tag": "Follow-up"}


def _f(name, re, im, **kw):
    scale = sum(abs(x) for x in re) + sum(abs(y) for y in im)
    return fn(name, "fft", re, im, rtol=1e-9, atol=1e-11 * max(scale, 1.0), **kw)


def tests():
    rng = random.Random(517)
    n8 = [math.cos(2 * math.pi * 3 * j / 8) for j in range(8)]
    t = [
        _f("One point", [5.0], [0.0], expected=[[5.0], [0.0]]),
        _f("Four points", [1.0, 2.0, 3.0, 4.0], [0.0] * 4, expected=[[10.0, -2.0, -2.0, -2.0], [0.0, 2.0, 0.0, -2.0]]),
        _f("A unit impulse", [1.0] + [0.0] * 7, [0.0] * 8, expected=[[1.0] * 8, [0.0] * 8]),
        _f("A constant", [2.0] * 8, [0.0] * 8, expected=[[16.0] + [0.0] * 7, [0.0] * 8]),
        # cos(2 pi 3 j / 8) puts n/2 = 4 at frequencies 3 and 5
        _f("A pure cosine", n8, [0.0] * 8, expected=[[0.0, 0.0, 0.0, 4.0, 0.0, 4.0, 0.0, 0.0], [0.0] * 8]),
        fn("Not a power of two", "fft", [1.0, 2.0, 3.0], [0.0] * 3, expected=None),
        fn("Empty", "fft", [], [], expected=None),
        _f("Complex input, 16 points", [round(rng.uniform(-1, 1), 3) for _ in range(16)],
           [round(rng.uniform(-1, 1), 3) for _ in range(16)]),
    ]
    for i, n in enumerate((256, 2048)):
        t.append(_f(f"Hidden: random signal, n = {n}", [rng.gauss(0, 1) for _ in range(n)],
                    [rng.gauss(0, 1) for _ in range(n)], hidden=True))
    t.append(_f("Hidden: prices, n = 1024", [100 + 0.1 * k + rng.gauss(0, 1) for k in range(1024)], [0.0] * 1024, hidden=True))
    t.append(_f("Hidden: two points", [3.0, -1.0], [0.5, 2.0], hidden=True))
    t.append(fn("Hidden: 1000 is not a power of two", "fft", [1.0] * 1000, [0.0] * 1000, expected=None, hidden=True))
    big = [rng.gauss(0, 1) for _ in range(65536)]
    t.append(_f("Hidden: n = 65536 (too big for the O(n^2) sum)", big, [0.0] * 65536, hidden=True))

    t += [
        fn("Follow-up: small product", "convolve", [1, 2, 3], [4, 5], expected=[4, 13, 22, 15], **F),
        fn("Follow-up: negative coefficients", "convolve", [1, -2, 3], [-4, 5], expected=[-4, 13, -22, 15], **F),
        fn("Follow-up: 11 squared", "convolve", [1, 1], [1, 1], expected=[1, 2, 1], **F),
        fn("Follow-up: empty", "convolve", [], [1, 2], expected=[], **F),
        fn("Follow-up: one coefficient", "convolve", [7], [3], expected=[21], **F),
        fn("Follow-up: hidden random, 300 by 77", "convolve", [rng.randint(-1000, 1000) for _ in range(300)],
           [rng.randint(-1000, 1000) for _ in range(77)], hidden=True, **F),
        fn("Follow-up: hidden all ones, 5000 by 5000", "convolve", [1] * 5000, [1] * 5000, hidden=True, **F),
        fn("Follow-up: hidden 16384 by 16384 (too big for the schoolbook product)", "convolve",
           [rng.randint(-1000, 1000) for _ in range(16384)], [rng.randint(-1000, 1000) for _ in range(16384)], hidden=True, **F),
    ]
    return t


def scale(n):
    return fn(f"n={n}", "fft", [math.sin(0.37 * k) for k in range(n)], [0.0] * n)


SCALE = {"sizes": [1024, 2048, 4096, 8192, 16384, 32768], "label": "n = len(re)", "per_op": False}
