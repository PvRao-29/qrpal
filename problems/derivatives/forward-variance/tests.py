import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
P2 = {"tag": "Part 2"}
F = {"tag": "Follow-up"}


def _curve(rng, n):
    Ts = sorted({round(rng.uniform(0.02, 10), 3) for _ in range(n)})
    w, vols = 0.0, []
    prev = 0.0
    for t in Ts:
        w += rng.uniform(0.005, 0.12) * (t - prev)        # positive forward variances
        prev = t
        vols.append(round((w / t) ** 0.5, 6))
    return Ts, vols


def tests():
    rng = random.Random(1616)
    ts, vs = [0.25, 0.5, 1.0], [0.2, 0.22, 0.21]
    t = [
        fn("A small term structure", "forward_vols", ts, vs, **T),
        # w = 0.045 at 0.5 and 0.04 at 1: negative forward variance
        fn("Calendar arbitrage", "forward_vols", [0.5, 1.0], [0.3, 0.2], expected=[0.3, None], **T),
        fn("Flat vol: flat forward vol", "forward_vols", [0.1, 1, 5], [0.25, 0.25, 0.25], expected=[0.25, 0.25, 0.25], **T),
        # w: 0.01 at 1, 0.04 at 2 -> forward variance 0.03
        fn("Rising vol by hand", "forward_vols", [1, 2], [0.1, 0.2 / 2 ** 0.5], expected=[0.1, 0.03 ** 0.5], **T),
        fn("Inverted but arbitrage-free", "forward_vols", [0.1, 0.5, 2], [0.5, 0.35, 0.25], **T),
        fn("Random curve", "forward_vols", *_curve(rng, 12), hidden=True, **T),
        fn("Part 2: between pillars", "interp_vol", ts, vs, 0.75, **P2, **T),
        fn("Part 2: on a pillar", "interp_vol", ts, vs, 0.5, expected=0.22, **P2, **T),
        fn("Part 2: before the first pillar", "interp_vol", ts, vs, 0.1, expected=0.2, **P2, **T),
        fn("Part 2: beyond the last pillar", "interp_vol", ts, vs, 3.0, **P2, **T),
        fn("Part 2: one pillar only", "interp_vol", [1.0], [0.3], 5.0, expected=0.3, **P2, **T),
        fn("Part 2: inside an arbitrage interval", "interp_vol", [0.5, 1.0], [0.3, 0.2], 0.75, expected=None, **P2),
        fn("Part 2: random curve", "interp_vol", *_curve(rng, 8), round(rng.uniform(0.01, 12), 4), hidden=True, **P2, **T),
        fn("Part 2: random curve, far out", "interp_vol", *_curve(rng, 5), 35.0, hidden=True, **P2, **T),
    ]
    t += [
        fn("Follow-up: flat vol, at the money", "forward_start_call", 100, 1.0, 0.5, 1.5, 0.03, 0.01, [1.0], [0.2], **F, **T),
        fn("Follow-up: term structure", "forward_start_call", 100, 1.05, 0.25, 1.0, 0.02, 0.0, ts, vs, **F, **T),
        fn("Follow-up: through an arbitrage", "forward_start_call", 100, 1.0, 0.5, 1.0, 0.0, 0.0, [0.5, 1.0], [0.3, 0.2],
           expected=None, **F),
        fn("Follow-up: random", "forward_start_call", 50, 0.9, 0.3, 2.0, 0.04, 0.02, *_curve(rng, 6), hidden=True, **F, **T),
    ]
    return t
