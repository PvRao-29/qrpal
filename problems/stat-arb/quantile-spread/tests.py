import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-12}
FU = {"tag": "Follow-up"}

S = [[0.3, -0.1, 0.5, 0.2, None, 0.9, -0.4], [1, 2, 3, 4, 5, 6, 7]]
R = [[0.01, -0.02, 0.03, 0.0, 0.05, 0.02, -0.01], [0.01, 0.0, -0.01, 0.02, 0.01, 0.03, 0.04]]


def panel(rng, T_, N, ic=0.05, missing=0.05, grid=None):
    S_, R_ = [], []
    for _ in range(T_):
        s_t, r_t = [], []
        for _ in range(N):
            z = rng.gauss(0, 1)
            sig = rng.choice(grid) if grid else round(z, 3)
            ret = round(0.02 * (ic * (sig if grid else z) + rng.gauss(0, 1)), 5)
            s_t.append(None if rng.random() < missing else sig)
            r_t.append(None if rng.random() < missing else ret)
        S_.append(s_t)
        R_.append(r_t)
    return S_, R_


def tests():
    rng = random.Random(9517)
    p1 = panel(rng, 12, 20)
    p2 = panel(rng, 60, 100, grid=[-2, -1, 0, 1, 2])           # a coarse score: many ties
    p3 = panel(rng, 120, 300, ic=0.03)
    p4 = panel(rng, 24, 10)                                     # deciles of ten names: often one per bucket
    return [
        fn("Worked example: buckets", "quantile_buckets", S[0], 3, expected=[1, 0, 2, 1, None, 2, 0]),
        fn("Ties share a bucket", "quantile_buckets", [1, 1, 1, 2], 2, expected=[0, 0, 0, 1]),
        fn("Fewer names than buckets", "quantile_buckets", [5, 3], 5, expected=[2, 0]),
        fn("One name per bucket", "quantile_buckets", [0.4, 0.1, 0.3, 0.2], 4, expected=[3, 0, 2, 1]),
        fn("All tied: everything in one middle bucket", "quantile_buckets", [7, 7, 7], 3, expected=[1, 1, 1]),
        fn("Nothing present", "quantile_buckets", [None, None], 3, expected=[None, None]),
        fn("Worked example: spreads", "quantile_spread", S, R, 3, expected=[0.04, 0.035], **T),
        fn("An empty top bucket has no spread", "quantile_spread", [[5, 3]], [[0.01, 0.02]], 5, expected=[None]),
        fn("All tied: no spread", "quantile_spread", [[7, 7, 7, 7]], [[0.01, 0.02, 0.0, 0.03]], 2, expected=[None]),
        fn("A missing return drops the name before bucketing", "quantile_spread", [[1, 2, 3, 4]], [[0.01, None, 0.03, 0.05]], 3,
           expected=[0.04], **T),
        fn("A year of monthly terciles", "quantile_spread", *p1, 3, **T),
        fn("Coarse score, quintiles, hidden", "quantile_spread", *p2, 5, hidden=True, **T),
        fn("Deciles of 300 names, hidden", "quantile_spread", *p3, 10, hidden=True, **T),
        fn("Deciles of ten names, hidden", "quantile_spread", *p4, 10, hidden=True, **T),
        fn("Bucket a big cross-section, hidden", "quantile_buckets", p3[0][0], 10, hidden=True),

        fn("Follow-up: worked example", "spread_summary", S, R, 3, expected=[0.0375, 15.0], **FU, **T),
        fn("Follow-up: one period is not enough", "spread_summary", S[:1], R[:1], 3, expected=None, **FU),
        fn("Follow-up: a year of terciles", "spread_summary", *p1, 3, **FU, **T),
        fn("Follow-up: coarse score, hidden", "spread_summary", *p2, 5, hidden=True, **FU, **T),
        fn("Follow-up: deciles of 300 names, hidden", "spread_summary", *p3, 10, hidden=True, **FU, **T),
    ]
