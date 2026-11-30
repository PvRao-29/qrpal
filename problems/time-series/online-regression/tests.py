import math
import random
from engine.spec import cls

C = "OnlineRegression"
FU = {"tag": "Follow-up", "float": True}


def up(x, y):
    return ["update", [x, y]]


B, R, V = ["beta", []], ["corr", []], ["residual_var", []]


def stream(rng, n, beta, noise, queries, every=1, flip_at=None):
    """n seeded (x, y) pairs with y = beta * x + noise; the given queries follow every `every`-th update."""
    ops = []
    for i in range(n):
        if flip_at is not None and i == flip_at:
            beta = -beta
        x = round(rng.gauss(0, 1.5), 3)
        y = round(beta * x + rng.gauss(0, noise), 3)
        ops.append(up(x, y))
        if (i + 1) % every == 0:
            ops.extend(queries)
    return ops


def tests():
    rng = random.Random(44)
    return [
        cls("No data yet", C, [0.5], [B], expected=[None]),
        cls("Worked example", C, [0.5], [up(1, 2), B, up(3, 2), B], expected=[None, 2.0, None, 0.8], float=True),
        cls("Three updates by hand", C, [0.25], [up(2, 1), B, up(-2, 3), B, up(4, 2), B],
            expected=[None, 0.5, None, 0.0, None, 2 / 7], float=True),
        cls("weight = 1 keeps only the latest pair", C, [1.0], [up(2, 3), up(4, -2), B], expected=[None, None, -0.5], float=True),
        cls("x has been zero throughout", C, [0.3], [up(0, 1), up(0, -2), B], expected=[None, None, None]),
        cls("y exactly proportional to x", C, [0.2], [up(1, 2), up(-3, -6), up(0.5, 1), up(2, 4), B],
            expected=[None, None, None, None, 2.0], float=True),
        cls("A short noisy stream", C, [0.2], [up(0.5, 0.2), B, up(-1.2, -0.9), B, up(0.8, 0.1), B, up(2.0, 1.4), B,
                                               up(-0.3, 0.4), B, up(1.1, 0.6), B], float=True),
        cls("Random stream, weight 0.1", C, [0.1], stream(rng, 80, 0.7, 1.0, [B]), hidden=True, float=True),
        cls("Random stream, weight 0.02", C, [0.02], stream(rng, 300, -1.3, 0.5, [B], every=3), hidden=True, float=True),
        cls("The true slope flips sign halfway", C, [0.15], stream(rng, 120, 0.9, 0.3, [B], every=2, flip_at=60), hidden=True, float=True),

        cls("Follow-up: no data yet", C, [0.5], [R, V], expected=[None, None], tag="Follow-up"),
        cls("Follow-up: worked example", C, [0.5], [up(1, 2), R, V, up(3, 2), R, V],
            expected=[None, 1.0, 0.0, None, 2 / math.sqrt(5), 0.8], **FU),
        cls("Follow-up: three updates by hand", C, [0.25], [up(2, 1), up(-2, 3), R, V, up(4, 2), R, V],
            expected=[None, None, 0.0, 3.0, None, 2 / math.sqrt(22.75), 3.25 - 4 / 7], **FU),
        cls("Follow-up: y has been zero throughout", C, [0.3], [up(1, 0), up(2, 0), B, R, V],
            expected=[None, None, 0.0, None, None], **FU),
        cls("Follow-up: x has been zero throughout", C, [0.3], [up(0, 1), up(0, -2), R, V], expected=[None, None, None, None], tag="Follow-up"),
        cls("Follow-up: perfectly anti-correlated", C, [0.4], [up(1, -3), up(-2, 6), up(0.5, -1.5), R, V],
            expected=[None, None, None, -1.0, 0.0], **FU),
        cls("Follow-up: a short noisy stream", C, [0.2], [up(0.5, 0.2), up(-1.2, -0.9), R, V, up(0.8, 0.1), R, V,
                                                         up(2.0, 1.4), R, V, up(-0.3, 0.4), up(1.1, 0.6), R, V], **FU),
        cls("Follow-up: random stream, weight 0.1", C, [0.1], stream(rng, 80, 0.7, 1.0, [R, V]), hidden=True, **FU),
        cls("Follow-up: random stream, weight 0.02", C, [0.02], stream(rng, 300, -1.3, 0.5, [B, R, V], every=3), hidden=True, **FU),
        cls("Follow-up: weak relationship", C, [0.05], stream(rng, 200, 0.05, 1.0, [R, V], every=2), hidden=True, **FU),
        cls("Follow-up: the true slope flips sign halfway", C, [0.15], stream(rng, 120, 0.9, 0.3, [R, V], every=2, flip_at=60),
            hidden=True, **FU),
    ]


def scale(n):
    rng = random.Random(n)
    ops = []
    for _ in range(n // 2):
        ops.append(up(round(rng.gauss(0, 1), 3), round(rng.gauss(0, 1), 3)))
        ops.append(B)
    return cls(f"n={n}", C, [0.05], ops)


SCALE = {"sizes": [2000, 4000, 8000, 16000, 32000, 64000], "label": "n = number of calls (updates and queries)", "per_op": True}
