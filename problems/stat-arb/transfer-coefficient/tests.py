import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
FU = {"tag": "Follow-up"}

A3 = [0.02, 0.01, -0.03]
V3 = [0.2, 0.2, 0.2]


def world(rng, n, ic=0.05):
    vols = [round(rng.uniform(0.15, 0.5), 3) for _ in range(n)]
    z = [rng.gauss(0, 1) for _ in range(n)]
    alphas = [round(ic * v * x, 6) for v, x in zip(vols, z)]
    raw = [rng.uniform(0.2, 1.0) for _ in range(n)]
    bench = [round(r / sum(raw), 5) for r in raw]
    return alphas, vols, bench


def tests():
    rng = random.Random(9516)
    w6, w12, w60 = world(rng, 6), world(rng, 12), world(rng, 60)
    z4 = [1, -1, 1, -1]
    s4 = [0.1, 0.2, 0.3, 0.4]
    a4 = [0.05 * s * z for s, z in zip(s4, z4)]
    opt4 = [a / s ** 2 for a, s in zip(a4, s4)]
    rnd = [round(rng.gauss(0, 0.05), 4) for _ in range(12)]
    return [
        fn("Equal vols: TC is a cosine", "transfer_coefficient", [1, 0, -1], [1, 1, 1], [1, 1, -1], expected=2 / math.sqrt(6), **T),
        fn("The optimal weights transfer everything", "transfer_coefficient", a4, s4, opt4, expected=1.0, **T),
        fn("Fundamental law: IR = IC sqrt(N)", "ex_ante_ir", a4, s4, opt4, expected=0.05 * 2, **T),
        fn("Weights against the alpha", "transfer_coefficient", a4, s4, [-w for w in opt4], expected=-1.0, **T),
        fn("Equal-weight long-short on the sign", "transfer_coefficient", a4, s4, [0.25 * z for z in z4], **T),
        fn("No position, no IR", "ex_ante_ir", A3, V3, [0, 0, 0], expected=None),
        fn("No alpha, no TC", "transfer_coefficient", [0, 0], [0.2, 0.3], [0.1, -0.1], expected=None),
        fn("Twelve names, random weights", "transfer_coefficient", w12[0], w12[1], rnd, **T),
        fn("Twelve names, random weights: IR", "ex_ante_ir", w12[0], w12[1], rnd, **T),
        fn("Sixty names, hidden", "transfer_coefficient", w60[0], w60[1], [round(rng.gauss(0, 0.01), 5) for _ in range(60)], hidden=True, **T),

        fn("Follow-up: no constraint binds", "long_only_active", A3, V3, [1, 1, 1], 10, expected=[0.05, 0.025, -0.075], **FU, **T),
        fn("Follow-up: one short limited by the benchmark", "long_only_active", A3, V3, [0.05, 0.05, 0.02], 10,
           expected=[0.0225, -0.0025, -0.02], **FU, **T),
        fn("Follow-up: nothing held, nothing to sell", "long_only_active", A3, V3, [0, 0, 0], 10, expected=[0.0, 0.0, 0.0], **FU, **T),
        fn("Follow-up: six names", "long_only_active", *w6, 20, **FU, **T),
        fn("Follow-up: twelve names, aggressive", "long_only_active", *w12, 2, **FU, **T),
        fn("Follow-up: twelve names, cautious, hidden", "long_only_active", *w12, 200, hidden=True, **FU, **T),
        fn("Follow-up: sixty names, hidden", "long_only_active", *w60, 5, hidden=True, **FU, **T),
    ]
