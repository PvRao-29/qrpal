import math
import random
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 1e-300}
G = {"rtol": 1e-9, "atol": 1e-12}        # statistics: zero only needs to be small


def _poisson(rng, lam):
    if lam > 200:
        return max(0, round(rng.gauss(lam, math.sqrt(lam))))
    u, k, logp = rng.random(), 0, -lam
    c = math.exp(logp)
    while c < u:
        k += 1
        logp += math.log(lam / k)
        c += math.exp(logp)
    return k


def tests():
    rng = random.Random(4510)
    t = [
        fn("chi-squared(1) at 3.84", "chi2_sf", 3.841458820694124, 1, expected=0.05, **T),
        fn("chi-squared(2) is an exponential", "chi2_sf", 6.0, 2, expected=math.exp(-3), **T),
        fn("chi-squared(1) at 1 is |Z| >= 1", "chi2_sf", 1.0, 1, expected=math.erfc(1 / math.sqrt(2)), **T),
        fn("chi-squared(4)", "chi2_sf", 10.0, 4, expected=math.exp(-5) * 6, **T),       # e^-y (1 + y), y = 5
        fn("Zero", "chi2_sf", 0.0, 7, expected=1.0, **T),
        fn("Far tail, df = 1", "chi2_sf", 1300.0, 1, **T),
        fn("Far tail, df = 51", "chi2_sf", 1200.0, 51, **T),
        fn("Near the median, df = 100", "chi2_sf", 99.0, 100, **T),
        fn("Two equal groups, no difference", "poisson_rate_lrt", [10, 10], [1.0, 1.0], expected=[0.0, 1, 1.0], **G),
        # 2 [20 log(20/15) + 10 log(10/15)]
        fn("Two groups, 20 against 10", "poisson_rate_lrt", [20, 10], [1.0, 1.0],
           expected=[2 * (20 * math.log(4 / 3) + 10 * math.log(2 / 3)), 1,
                     math.erfc(math.sqrt(20 * math.log(4 / 3) + 10 * math.log(2 / 3)))], **G),
        fn("Different exposures", "poisson_rate_lrt", [12, 30, 7], [2.0, 4.5, 1.0], **G),
        fn("A group with no events", "poisson_rate_lrt", [0, 9, 4], [1.0, 1.0, 1.0], **G),
        fn("No events anywhere", "poisson_rate_lrt", [0, 0], [3.0, 1.0], expected=[0.0, 1, 1.0], **G),
        fn("A huge difference", "poisson_rate_lrt", [2000, 500], [1.0, 1.0], **T),
        # counts near 1e15 that differ by a few 1e7: the terms c log(c / e) are near 3e7 and almost cancel to 1.4
        fn("Huge counts, small difference", "poisson_rate_lrt",
           [10 ** 15 + 30_000_000, 10 ** 15 - 20_000_000, 10 ** 15 - 10_000_000], [1.0, 1.0, 1.0], **G),
    ]
    for i in range(4):
        k = rng.randint(2, 30)
        ts = [round(rng.uniform(0.5, 5), 2) for _ in range(k)]
        lam = 10 ** rng.uniform(0, 3)
        bump = rng.choice([1.0, 1.0, 1.3])
        cs = [_poisson(rng, lam * x * (bump if j == 0 else 1.0)) for j, x in enumerate(ts)]
        t.append(fn(f"Random groups, hidden #{i + 1}", "poisson_rate_lrt", cs, ts, hidden=True, **G))
    t.append(fn("Far tail, hidden", "chi2_sf", 1350.0, 2, hidden=True, **T))
    t.append(fn("Many degrees of freedom, hidden", "chi2_sf", 1200.0, 100, hidden=True, **T))
    t.append(fn("Small statistic, hidden", "chi2_sf", 0.3, 9, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: a perfectly independent table", "independence_lrt", [[10, 20], [30, 60]], expected=[0.0, 1, 1.0], **F, **G),
        fn("Follow-up: a 2 x 2 table", "independence_lrt", [[30, 10], [10, 30]], **F, **G),
        fn("Follow-up: a 3 x 4 table with a zero", "independence_lrt", [[5, 0, 12, 7], [9, 4, 3, 10], [2, 8, 6, 1]], **F, **G),
        fn("Follow-up: overwhelming dependence", "independence_lrt", [[400, 10], [15, 380]], **F, **T),
    ]
    for i in range(3):
        r, c = rng.randint(2, 6), rng.randint(2, 6)
        tab = [[rng.randint(0, 60) + 1 for _ in range(c)] for _ in range(r)]
        t.append(fn(f"Follow-up: random table, hidden #{i + 1}", "independence_lrt", tab, hidden=True, **F, **G))
    return t
