import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
FU = {"tag": "Follow-up"}

TA, PA = [0, 2, 5, 6], [0, 1, 3, 2]
TB, PB = [0, 3, 4, 7], [0, 2, 1, 4]


def trades(rng, length, rho, pa, pb, vol=1e-4):
    """Two log prices: correlated random walks on integer milliseconds 0..length-1, each observed at the
    milliseconds where it trades (independently with probability pa or pb; both always print at 0)."""
    a = b = 0.0
    ta, xa, tb, xb = [], [], [], []
    for t in range(length):
        if t:
            z1, z2 = rng.gauss(0, 1), rng.gauss(0, 1)
            a += vol * z1
            b += vol * (rho * z1 + math.sqrt(1 - rho * rho) * z2)
        if t == 0 or rng.random() < pa:
            ta.append(t)
            xa.append(round(a, 7))
        if t == 0 or rng.random() < pb:
            tb.append(t)
            xb.append(round(b, 7))
    return ta, xa, tb, xb


def tests():
    rng = random.Random(9520)
    small = trades(rng, 60, 0.7, 0.3, 0.2)
    mid = trades(rng, 5000, 0.5, 0.1, 0.03)
    big = trades(rng, 150000, 0.6, 0.2, 0.15)
    sync_t = list(range(0, 50, 5))
    sync_a = [round(rng.gauss(0, 1), 3) for _ in sync_t]
    sync_b = [round(rng.gauss(0, 1), 3) for _ in sync_t]
    grid_mid = list(range(0, 5000, 10))
    return [
        fn("Worked example", "hy_cov", TA, PA, TB, PB, expected=7.0, **T),
        fn("Worked example, legs swapped", "hy_cov", TB, PB, TA, PA, expected=7.0, **T),
        fn("Worked example: correlation", "hy_corr", TA, PA, TB, PB, expected=7 / math.sqrt(84), **T),
        fn("Touching intervals do not overlap", "hy_cov", [0, 2], [0, 1], [2, 5], [0, 3], expected=0.0, **T),
        fn("Disjoint trading hours", "hy_cov", [0, 1, 2], [0, 1, 0], [5, 6, 7], [0, 2, 1], expected=0.0, **T),
        fn("One print: no increments", "hy_cov", [3], [1.5], TB, PB, expected=0.0, **T),
        fn("A series with itself is its realised variance", "hy_cov", TA, PA, TA, PA, expected=6.0, **T),
        fn("Synchronous prints: realised covariance", "hy_cov", sync_t, sync_a, sync_t, sync_b,
           expected=sum((sync_a[i] - sync_a[i - 1]) * (sync_b[i] - sync_b[i - 1]) for i in range(1, len(sync_t))), **T),
        fn("A flat series has no correlation", "hy_corr", [0, 1, 2], [5, 5, 5], TB, PB, expected=None),
        fn("A minute of trades", "hy_cov", *small, **T),
        fn("A minute of trades: correlation", "hy_corr", *small, **T),
        fn("Five seconds, one leg rarely trades, hidden", "hy_corr", *mid, hidden=True, **T),
        fn("Two and a half minutes of busy trading, hidden", "hy_cov", *big, hidden=True, **T),
        fn("Busy trading: correlation, hidden", "hy_corr", *big, hidden=True, **T),

        fn("Follow-up: previous tick misses the co-movement", "previous_tick_cov", TA, PA, TB, PB, [0, 2, 4, 6, 8], expected=0.0, **FU, **T),
        fn("Follow-up: one coarse interval", "previous_tick_cov", TA, PA, TB, PB, [0, 8], expected=8.0, **FU, **T),
        fn("Follow-up: grid points before the first trade are dropped", "previous_tick_cov", [5, 6], [0, 1], [5, 7], [0, 2], [0, 1, 6, 9],
           expected=0.0, **FU, **T),
        fn("Follow-up: a minute, every 5 ms", "previous_tick_cov", *small, list(range(0, 60, 5)), **FU, **T),
        fn("Follow-up: five seconds, every 10 ms, hidden", "previous_tick_cov", *mid, grid_mid, hidden=True, **FU, **T),
        fn("Follow-up: busy trading, every second, hidden", "previous_tick_cov", *big, list(range(0, 150000, 1000)), hidden=True, **FU, **T),
    ]


def scale(n):
    rng = random.Random(n)
    ta = sorted(rng.sample(range(4 * n), n))
    tb = sorted(rng.sample(range(4 * n), n))
    return fn(f"n={n}", "hy_cov", ta, [round(rng.gauss(0, 1), 4) for _ in ta], tb, [round(rng.gauss(0, 1), 4) for _ in tb])


SCALE = {"sizes": [2000, 4000, 8000, 16000, 32000, 64000], "label": "n = prints per series", "per_op": False}
