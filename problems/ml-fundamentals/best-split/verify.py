"""Independent oracle for best-split: brute force. Every candidate threshold (midpoint of consecutive distinct x)
re-partitions the rows and recomputes both sides' SSE from scratch in exact fractions (inputs read as the decimals
they are written as), so the statement's exact-tie rule (smallest threshold) is applied exactly. Covers n <= 400."""
from fractions import Fraction as F


def _q(v):
    return F(repr(v)) if isinstance(v, float) else F(v)


def _sse(vals):
    if not vals:
        return F(0)
    m = sum(vals) / len(vals)
    return sum((v - m) ** 2 for v in vals)


def _best(x, y):
    X, Y = [_q(v) for v in x], [_q(v) for v in y]
    vs = sorted(set(X))
    if len(vs) < 2:
        return None
    best = None
    for a, b in zip(vs, vs[1:]):
        t = (a + b) / 2
        cost = _sse([yy for xx, yy in zip(X, Y) if xx < t]) + _sse([yy for xx, yy in zip(X, Y) if xx >= t])
        if best is None or cost < best[1]:
            best = (t, cost)
    return best, _sse(Y)


def best_split(x, y):
    r = _best(x, y)
    return None if r is None else [float(r[0][0]), float(r[0][1])]


def split_gain(x, y):
    r = _best(x, y)
    return 0.0 if r is None else float(r[1] - r[0][1])


def covers(t):
    return len(t["args"][0]) <= 400
