import math
import random
from engine.spec import fn

T = {"rtol": 1e-6, "atol": 1e-9}
FU = {"tag": "Follow-up", "rtol": 1e-6, "atol": 1e-9}

SIG = [0.8, -0.3, 1.2, 0.1, -1.1, 0.4, -0.6, 1.5, -0.2, 0.3]
RET = [0.5, 0.1, 0.9, -0.4, -0.7, -0.1, 0.2, 0.6, -0.3, 0.4]


def cross_section(rng, n, strength, outliers=0):
    """A seeded signal and the returns that follow it; optionally a few wild return outliers."""
    sig = [round(rng.gauss(0, 1), 3) for _ in range(n)]
    ret = [round(strength * s + rng.gauss(0, 1), 3) for s in sig]
    for _ in range(outliers):
        ret[rng.randrange(n)] = round(rng.choice([-1, 1]) * rng.uniform(15, 40), 3)
    return sig, ret


def decaying(rng, n, half_life):
    """A persistent signal whose effect on later returns fades with the lag."""
    phi = 0.5 ** (1 / half_life)
    s, sig, ret = 0.0, [], []
    for _ in range(n):
        ret.append(round(0.3 * s + rng.gauss(0, 1), 3))       # this period's return depends on the previous signal
        s = phi * s + rng.gauss(0, 1)
        sig.append(round(s, 3))
    return sig, ret


def tests():
    rng = random.Random(47)
    weak = cross_section(rng, 400, 0.05)
    strong = cross_section(rng, 60, 0.5)
    fat = cross_section(rng, 200, 0.2, outliers=4)
    grades = [rng.randint(1, 5) for _ in range(150)]                       # a signal with heavy ties
    grade_ret = [round(0.1 * g + rng.gauss(0, 1), 2) for g in grades]
    slow = decaying(rng, 500, 4.0)
    fast = decaying(rng, 300, 0.7)
    return [
        fn("Three points by hand", "ic", [1, 2, 3], [1, 2, 4], expected=math.sqrt(27 / 28), **T),
        fn("Perfect linear relation", "ic", [1, 2, 3, 4], [2, 4, 6, 8], expected=1.0, **T),
        fn("Uncorrelated by symmetry", "ic", [1, 2, 3, 4], [1, -1, -1, 1], expected=0.0, **T),
        fn("Ten observations", "ic", SIG, RET, **T),
        fn("Constant signal", "ic", [3, 3, 3], [1, 2, 3], expected=None),
        fn("One observation", "ic", [1], [2], expected=None),
        fn("Weak signal, 400 names", "ic", weak[0], weak[1], hidden=True, **T),
        fn("Strong signal, 60 names", "ic", strong[0], strong[1], hidden=True, **T),
        fn("Returns with outliers", "ic", fat[0], fat[1], hidden=True, **T),
        fn("Constant returns", "ic", [1, 2, 3, 4], [5, 5, 5, 5], expected=None, hidden=True),

        fn("Follow-up: two swaps", "rank_ic", [1, 2, 3, 4, 5], [2, 1, 4, 3, 5], expected=0.8, **FU),
        fn("Follow-up: an outlier does not move the rank IC", "rank_ic", [1, 2, 3, 4, 1000], [2, 1, 4, 3, 5], expected=0.8, **FU),
        fn("Follow-up: ties share the average rank", "rank_ic", [1, 2, 2, 3], [1, 3, 2, 4], expected=math.sqrt(0.9), **FU),
        fn("Follow-up: monotone but not linear", "rank_ic", [1, 2, 3], [10, 20, 35], expected=1.0, **FU),
        fn("Follow-up: rank IC of a constant signal", "rank_ic", [2, 2, 2, 2], [1, 2, 3, 4], expected=None, tag="Follow-up"),
        fn("Follow-up: signal leads returns by two", "ic_decay", [1, -1, 2, -2, 3, -3], [0, 0, 1, -1, 2, -2], 3,
           expected=[-13 / math.sqrt(172), 1.0, -19 / math.sqrt(364)], **FU),
        fn("Follow-up: lags run off the end", "ic_decay", [1, 2, 3], [1, 3, 2], 3, expected=[-1.0, None, None], **FU),
        fn("Follow-up: decay of ten observations", "ic_decay", SIG, RET, 4, **FU),
        fn("Follow-up: rank IC with outliers", "rank_ic", fat[0], fat[1], hidden=True, **FU),
        fn("Follow-up: rank IC with heavy ties", "rank_ic", grades, grade_ret, hidden=True, **FU),
        fn("Follow-up: rank IC, ties on both sides", "rank_ic", grades, [rng.randint(-2, 2) for _ in grades], hidden=True, **FU),
        fn("Follow-up: slow decay", "ic_decay", slow[0], slow[1], 12, hidden=True, **FU),
        fn("Follow-up: fast decay", "ic_decay", fast[0], fast[1], 6, hidden=True, **FU),
    ]
