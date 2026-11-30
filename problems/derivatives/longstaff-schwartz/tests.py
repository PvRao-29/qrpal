import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
P2 = {"tag": "Part 2"}
F = {"tag": "Follow-up"}

LS8 = [[1.09, 1.08, 1.34], [1.16, 1.26, 1.54], [1.22, 1.07, 1.03], [0.93, 0.97, 0.92],
       [1.11, 1.56, 1.52], [0.76, 0.77, 0.90], [0.92, 0.84, 1.01], [0.88, 1.22, 1.34]]


def _gbm(seed, M, N, S0, r, vol, dt):
    rng = random.Random(seed)
    out = []
    for _ in range(M):
        s, p = S0, []
        for _ in range(N):
            s *= math.exp((r - vol * vol / 2) * dt + vol * math.sqrt(dt) * rng.gauss(0, 1))
            p.append(round(s, 6))
        out.append(p)
    return out


def tests():
    g1 = _gbm(1, 400, 10, 40, 0.06, 0.2, 0.1)
    g2 = _gbm(2, 2000, 50, 36, 0.06, 0.2, 0.02)
    t = [
        # the classic eight-path example: 0.1144
        fn("The eight-path example", "lsm_put", 1.0, 1.1, 0.06, 1.0, LS8, expected=0.1144, rtol=1e-3),
        fn("The eight-path example, exactly", "lsm_put", 1.0, 1.1, 0.06, 1.0, LS8, **T),
        fn("One path, one date", "lsm_put", 100, 110, 0.05, 1.0, [[95.0]], expected=15 * math.exp(-0.05), **T),
        fn("Exercise at once beats waiting", "lsm_put", 50, 100, 0.1, 0.25, [[55.0, 52.0], [48.0, 47.0], [51.0, 60.0]],
           expected=50.0, **T),
        fn("Too few in-the-money prices: no exercise before expiry", "lsm_put", 100, 100, 0.05, 0.5,
           [[90.0, 80.0], [110.0, 120.0], [105.0, 95.0], [90.0, 101.0]], **T),
        fn("400 GBM paths, 10 dates", "lsm_put", 40, 40, 0.06, 0.1, g1, **T),
        fn("Zero rate", "lsm_put", 40, 40, 0.0, 0.1, _gbm(3, 300, 8, 40, 0.0, 0.3, 0.1), **T),
        fn("Hidden: 2000 paths, 50 dates", "lsm_put", 36, 40, 0.06, 0.02, g2, hidden=True, **T),
        fn("Hidden: out of the money", "lsm_put", 44, 40, 0.06, 0.1, _gbm(4, 800, 10, 44, 0.06, 0.4, 0.1), hidden=True, **T),
        fn("Part 2: stopping dates of the example", "lsm_stopping", 1.0, 1.1, 0.06, 1.0, LS8,
           expected=[0, 0, 3, 1, 0, 1, 1, 1], **P2),
        fn("Part 2: 400 GBM paths", "lsm_stopping", 40, 40, 0.06, 0.1, g1, **P2),
        fn("Part 2: hidden", "lsm_stopping", 36, 40, 0.06, 0.02, g2[:500], hidden=True, **P2),
        fn("Follow-up: out of sample on the GBM paths", "lsm_out_of_sample", 40, 40, 0.06, 0.1, g1,
           _gbm(5, 400, 10, 40, 0.06, 0.2, 0.1), **F, **T),
        fn("Follow-up: hidden", "lsm_out_of_sample", 36, 40, 0.06, 0.02, g2[:1000], g2[1000:], hidden=True, **F, **T),
    ]
    return t
