"""Independent oracle for channel capacity: direct optimisation over the input simplex, no Blahut-Arimoto.

- bsc_capacity: the mutual information of the 2 x 2 channel maximised over the input probability a by bisection
  on the sign of dI/da (I is concave in a), in 50-digit decimals. No use of 1 - H2(eps).
- input_information: H(Y) - H(Y | X) in 50-digit decimals (the reference sums W log(W / q)).
- channel_capacity:
  * 1 input: 0. 2 inputs: maximise I over a in [0, 1] by bisection on dI/da = D(W_0 || q) - D(W_1 || q).
  * 3 inputs: an outer golden-section search over the first input's mass a of the concave function
    g(a) = max_t I(a, (1 - a) t, (1 - a)(1 - t)), each inner maximum by bisection on the derivative in t.
  * otherwise, if all rows are permutations of each other and all column sums are equal (a weakly symmetric
    channel), the uniform input is optimal and C = log2 |Y| - H(row): evaluated as input_information(uniform).
  covers() skips any other channel (none of the tests).

check() tests properties on the reference: C >= I(r) for random inputs, C <= log2 min(|X|, |Y|), duplicating an
input or permuting outputs leaves C unchanged, composing with a second channel never increases it (data
processing), and bsc_capacity agrees with channel_capacity on the 2 x 2 matrix.
"""
import math
from decimal import Decimal as D, getcontext

getcontext().prec = 50
LN2D = D(2).ln()


def _hd(ps):
    return -sum(p * p.ln() for p in ps if p > 0)


def input_information(px, W):
    P = [D(v) for v in px]
    M = [[D(v) for v in r] for r in W]
    q = [sum(P[x] * M[x][y] for x in range(len(P))) for y in range(len(M[0]))]
    return float((_hd(q) - sum(P[x] * _hd(M[x]) for x in range(len(P)))) / LN2D)


def bsc_capacity(eps):
    e = D(eps)
    M = [[1 - e, e], [e, 1 - e]]

    def info(a):
        q = [a * M[0][y] + (1 - a) * M[1][y] for y in range(2)]
        return _hd(q) - a * _hd(M[0]) - (1 - a) * _hd(M[1])

    def slope(a):
        q = [a * M[0][y] + (1 - a) * M[1][y] for y in range(2)]
        dx = [sum(M[x][y] * (M[x][y] / q[y]).ln() for y in range(2) if M[x][y] > 0) for x in range(2)]
        return dx[0] - dx[1]

    lo, hi = D("1e-40"), 1 - D("1e-40")
    if e in (0, 1) or e * 2 == 1:
        return float(info(D("0.5")) / LN2D)
    for _ in range(170):
        mid = (lo + hi) / 2
        if slope(mid) > 0:
            lo = mid
        else:
            hi = mid
    return float(info((lo + hi) / 2) / LN2D)


def _info(r, W):
    ny = len(W[0])
    q = [sum(r[x] * W[x][y] for x in range(len(r))) for y in range(ny)]
    return math.fsum(r[x] * W[x][y] * math.log(W[x][y] / q[y])
                     for x in range(len(r)) for y in range(ny) if r[x] > 0 and W[x][y] > 0)


def _dx(r, W, x):
    q = [sum(r[i] * W[i][y] for i in range(len(r))) for y in range(len(W[0]))]
    return math.fsum(W[x][y] * math.log(W[x][y] / q[y]) for y in range(len(q)) if W[x][y] > 0)


def _best_pair(W0, W1, scale=1.0, rest=None):
    """max over t in [0, 1] of I with input (scale t, scale (1 - t)) on rows W0, W1 plus a fixed (row, mass)."""
    rows = [W0, W1] + ([rest[0]] if rest else [])

    def r_of(t):
        return [scale * t, scale * (1 - t)] + ([rest[1]] if rest else [])

    def slope(t):
        r = r_of(t)
        return _dx(r, rows, 0) - _dx(r, rows, 1)

    lo, hi = 0.0, 1.0                  # midpoints only: at an end point a log ratio can be infinite
    for _ in range(80):
        mid = (lo + hi) / 2
        if slope(mid) > 0:
            lo = mid
        else:
            hi = mid
    return _info(r_of((lo + hi) / 2), rows)


def _weakly_symmetric(W):
    rows = [sorted(r) for r in W]
    cols = [sum(W[x][y] for x in range(len(W))) for y in range(len(W[0]))]
    return all(r == rows[0] for r in rows) and max(cols) - min(cols) < 1e-12


def channel_capacity(W):
    nx = len(W)
    if nx == 1:
        return 0.0
    if nx == 2:
        return max(0.0, _best_pair(W[0], W[1]) / math.log(2))
    if nx == 3:
        g = lambda a: _best_pair(W[1], W[2], 1 - a, (W[0], a))
        lo, hi = 0.0, 1.0
        gr = (math.sqrt(5) - 1) / 2
        a, b = hi - gr * (hi - lo), lo + gr * (hi - lo)
        ga, gb = g(a), g(b)
        for _ in range(90):
            if ga < gb:
                lo, a, ga = a, b, gb
                b = lo + gr * (hi - lo)
                gb = g(b)
            else:
                hi, b, gb = b, a, ga
                a = hi - gr * (hi - lo)
                ga = g(a)
        best = max(ga, gb)
        return max(0.0, best / math.log(2))
    if _weakly_symmetric(W):
        return input_information([1 / nx] * nx, W)
    raise ValueError("no independent method for this channel")


def covers(t):
    if t["call"] != "channel_capacity":
        return True
    W = t["args"][0]
    return len(W) <= 3 or _weakly_symmetric(W)


TOLERANCE = {"rtol": 1e-9, "atol": 1e-10}


def check(ref):
    import random
    rng = random.Random(31)
    fails = []
    cap, inf = ref["channel_capacity"], ref["input_information"]
    for _ in range(60):
        nx, ny = rng.randint(1, 5), rng.randint(1, 5)
        W = [[rng.random() * (rng.random() > 0.25) for _ in range(ny)] for _ in range(nx)]
        W = [[v / sum(r) for v in r] if sum(r) > 0 else [1 / ny] * ny for r in W]
        C = cap(W)
        for _ in range(5):
            r = [rng.random() for _ in range(nx)]
            r = [v / sum(r) for v in r]
            if inf(r, W) > C + 1e-9:
                fails.append(f"an input beats the capacity: {inf(r, W)} > {C}")
        if C > math.log2(min(nx, ny)) + 1e-9:
            fails.append(f"capacity {C} above log2 min(|X|, |Y|)")
        if abs(cap(W + [W[0]]) - C) > 1e-9:
            fails.append("duplicating an input changed the capacity")
        perm = list(range(ny))
        rng.shuffle(perm)
        if abs(cap([[row[j] for j in perm] for row in W]) - C) > 1e-9:
            fails.append("relabelling outputs changed the capacity")
        nz = rng.randint(1, 4)
        K = [[rng.random() for _ in range(nz)] for _ in range(ny)]
        K = [[v / sum(r) for v in r] for r in K]
        WK = [[sum(W[x][y] * K[y][z] for y in range(ny)) for z in range(nz)] for x in range(nx)]
        if cap(WK) > C + 1e-9:
            fails.append("a second channel after the first increased capacity")
    for e in [0.0, 1e-9, 0.01, 0.2, 0.37, 0.5, 0.8, 1.0]:
        if abs(ref["bsc_capacity"](e) - cap([[1 - e, e], [e, 1 - e]])) > 1e-9:
            fails.append(f"bsc_capacity({e}) disagrees with channel_capacity")
    return fails
