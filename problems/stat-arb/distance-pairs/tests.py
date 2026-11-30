import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
FU = {"tag": "Follow-up"}

A = [10, 11, 12, 11]
B = [20, 21, 23, 22]
C = [5, 6, 5, 6]
PA = [40, 41.2, 39.6, 41.6, 41.6, 40.4, 41.4, 41.2, 41.6, 41.6]
PB = [50, 51, 50, 52, 51, 50, 52, 53, 52, 51]


def walk(rng, n, p0, vol):
    p, out = p0, []
    for _ in range(n):
        out.append(round(p, 2))
        p = max(1.0, p * (1 + rng.gauss(0, vol)))
    return out


def universe(rng, n_stocks, n_days, n_twins=0):
    """Independent random walks, plus some 'twins': a stock that follows another's returns plus a little noise."""
    out = [walk(rng, n_days, rng.uniform(10, 200), rng.uniform(0.01, 0.03)) for _ in range(n_stocks - n_twins)]
    for _ in range(n_twins):
        src = rng.choice(out[:n_stocks - n_twins])
        p0, p, tw = rng.uniform(10, 200), None, []
        for t in range(n_days):
            r = src[t] / src[t - 1] - 1 if t else 0.0
            p = p0 if t == 0 else max(1.0, p * (1 + r + rng.gauss(0, 0.003)))
            tw.append(round(p, 2))
        out.insert(rng.randrange(len(out) + 1), tw)
    return out


def tests():
    rng = random.Random(9501)
    small = universe(rng, 6, 40, 1)
    mid = universe(rng, 25, 250, 4)
    big = universe(rng, 60, 500, 6)
    flat = [[50.0] * 30, [12.0] * 30, walk(rng, 30, 30, 0.02)]
    twin = walk(rng, 120, 25, 0.02)
    dupes = [twin, walk(rng, 120, 60, 0.02), [round(2 * p, 2) for p in twin], walk(rng, 120, 40, 0.02)]
    fa, fb = small[0], small[1]
    pa, pb = mid[3], mid[7]
    return [
        fn("Normalised path", "normalised_path", [20, 22, 21, 25], expected=[1.0, 1.1, 1.05, 1.25], **T),
        fn("Distance A-B", "ssd", A, B, expected=0.005, **T),
        fn("Distance A-C", "ssd", A, C, expected=0.06, **T),
        fn("Price level does not matter", "ssd", [10, 12, 9], [100, 120, 90], expected=0.0, **T),
        fn("A single day", "ssd", [7], [3], expected=0.0, **T),
        fn("Worked example: the two closest pairs", "closest_pairs", [A, B, C], 2, expected=[[0, 1], [1, 2]]),
        fn("Asking for more pairs than exist", "closest_pairs", [A, B, C], 10, expected=[[0, 1], [1, 2], [0, 2]]),
        fn("One stock has no pairs", "closest_pairs", [A], 3, expected=[]),
        fn("Flat prices tie at zero distance", "closest_pairs", flat, 3, expected=[[0, 1], [0, 2], [1, 2]]),
        fn("A stock and its double tie with the same partner", "closest_pairs", dupes, 4),
        fn("Six stocks with one twin", "closest_pairs", small, 5),
        fn("Distance on a random pair", "ssd", small[2], small[4], **T),
        fn("Twenty-five stocks, top ten", "closest_pairs", mid, 10, hidden=True),
        fn("Sixty stocks, top twenty", "closest_pairs", big, 20, hidden=True),
        fn("Distance, hidden", "ssd", big[5], big[11], hidden=True, **T),
        fn("Normalised path, hidden", "normalised_path", big[0][:200], hidden=True, **T),

        fn("Follow-up: worked example", "divergence_positions", PA, PB, 4, 2.0, expected=[-1, -1, 0, 1, 0, -1], **FU),
        fn("Follow-up: a gap that never moves has no scale", "divergence_positions", [10, 11, 12, 13, 14], [20, 22, 24, 26, 25], 3, 1.0,
           expected=None, **FU),
        fn("Follow-up: formation window too long", "divergence_positions", PA, PB, 11, 2.0, expected=None, **FU),
        fn("Follow-up: the whole sample is formation", "divergence_positions", PA, PB, 10, 2.0, expected=[], **FU),
        fn("Follow-up: a pair from the small universe", "divergence_positions", fa, fb, 20, 1.0, **FU),
        fn("Follow-up: a year of trading, hidden", "divergence_positions", pa, pb, 120, 2.0, hidden=True, **FU),
        fn("Follow-up: twins, hidden", "divergence_positions", dupes[0], dupes[2], 60, 0.5, hidden=True, **FU),
        fn("Follow-up: long history, hidden", "divergence_positions", big[1], big[2], 250, 1.5, hidden=True, **FU),
    ]
