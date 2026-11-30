import math
import random
from engine.spec import fn

T = {"rtol": 1e-6}        # iterative: rounding differences between correct implementations can grow a little
L = {"rtol": 1e-9}        # the log-likelihood is a closed-form sum
CLASSIC_H, CLASSIC_N = [5, 9, 8, 4, 7], [10, 10, 10, 10, 10]
BIG_H, BIG_N = [1500, 620, 1480, 600, 1530], [2000, 2000, 2000, 2000, 2000]
MIXED_H, MIXED_N = [3, 18, 2, 40, 9, 11], [10, 20, 5, 50, 30, 12]


def _plain(heads, flips, theta_a, theta_b, iterations, weight_a=None):
    """EM straight from Bayes' rule with plain probabilities, no logarithms (independent of solution.py; only
    valid for short sessions, where theta^h (1 - theta)^(n - h) does not underflow)."""
    a, b = theta_a, theta_b
    w = 0.5 if weight_a is None else weight_a
    for _ in range(iterations):
        r = []
        for h, n in zip(heads, flips):
            pa = w * a ** h * (1 - a) ** (n - h)
            pb = (1 - w) * b ** h * (1 - b) ** (n - h)
            r.append(pa / (pa + pb))
        a, b = (sum(x * h for x, h in zip(r, heads)) / sum(x * n for x, n in zip(r, flips)),
                sum((1 - x) * h for x, h in zip(r, heads)) / sum((1 - x) * n for x, n in zip(r, flips)))
        if weight_a is not None:
            w = sum(r) / len(r)
    return [a, b] if weight_a is None else [a, b, w]


def _sessions(rng, count, lo, hi, theta_a, theta_b, weight_a=0.5):
    heads, flips = [], []
    for _ in range(count):
        n = rng.randint(lo, hi)
        p = theta_a if rng.random() < weight_a else theta_b
        heads.append(sum(1 for _ in range(n) if rng.random() < p))
        flips.append(n)
    return heads, flips


def tests():
    rng = random.Random(7807)
    t = [
        fn("Five sessions of ten flips, one iteration", "em_two_coins", CLASSIC_H, CLASSIC_N, 0.6, 0.5, 1,
           expected=_plain(CLASSIC_H, CLASSIC_N, 0.6, 0.5, 1), **T),
        fn("Five sessions of ten flips, ten iterations", "em_two_coins", CLASSIC_H, CLASSIC_N, 0.6, 0.5, 10, **T),
        fn("Two sessions by hand", "em_two_coins", [2, 0], [2, 2], 0.9, 0.1, 1, expected=[81 / 82, 1 / 82], **T),
        fn("Zero iterations returns the start", "em_two_coins", CLASSIC_H, CLASSIC_N, 0.6, 0.5, 0, expected=[0.6, 0.5], **T),
        fn("Identical starting values never separate", "em_two_coins", CLASSIC_H, CLASSIC_N, 0.5, 0.5, 3,
           expected=[0.66, 0.66], **T),
        fn("Sessions of different lengths, two iterations", "em_two_coins", MIXED_H, MIXED_N, 0.7, 0.4, 2,
           expected=_plain(MIXED_H, MIXED_N, 0.7, 0.4, 2), **T),
        fn("All-heads and no-heads sessions", "em_two_coins", [0, 10, 1, 9, 0, 10, 2], [10] * 7, 0.7, 0.3, 4, **T),
        fn("Two thousand flips per session", "em_two_coins", BIG_H, BIG_N, 0.6, 0.4, 3,
           expected=[4510 / 6000, 1220 / 4000], **T),
        # One coin explains every session overwhelmingly (likelihood ratio 4^3000). The other coin's weights are
        # all below 1e-1000, but its update is their *ratio*: with a single session it is that session's h / n.
        fn("One coin explains everything", "em_two_coins", [4000], [5000], 0.8, 0.2, 1, expected=[0.8, 0.8], **T),
    ]
    # Two sessions, both far likelier under A. B's weights differ by a factor 4^200, so B's estimate is the
    # 3900/5000 session's own ratio, to within 1e-100; A gets both sessions with weight ~1.
    t.append(fn("Both sessions favour one coin", "em_two_coins", [4000, 3900], [5000, 5000], 0.8, 0.2, 1,
                expected=[0.79, 0.78], hidden=True, **T))
    h, n = _sessions(rng, 40, 20, 20, 0.75, 0.4)
    t.append(fn("Forty random sessions, 25 iterations", "em_two_coins", h, n, 0.6, 0.5, 25, hidden=True, **T))
    h, n = _sessions(rng, 100, 5, 60, 0.35, 0.7)
    t.append(fn("A hundred sessions of mixed length, 3 iterations", "em_two_coins", h, n, 0.4, 0.6, 3, hidden=True, **T))
    h, n = _sessions(rng, 12, 1500, 4000, 0.52, 0.47)
    t.append(fn("Long sessions, close coins, 2 iterations", "em_two_coins", h, n, 0.51, 0.5, 2, hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: one session, one head in two", "em_log_likelihood", [1], [2], 0.5, 0.5, expected=math.log(0.5), **F, **L),
        fn("Follow-up: five sessions at the starting values", "em_log_likelihood", CLASSIC_H, CLASSIC_N, 0.6, 0.5, **F, **L),
        fn("Follow-up: two thousand flips per session", "em_log_likelihood", BIG_H, BIG_N, 0.75, 0.3, **F, **L),
    ]
    h, n = _sessions(rng, 60, 10, 30, 0.8, 0.55)
    a, b = _plain(h, n, 0.7, 0.6, 3)
    t.append(fn("Follow-up: log-likelihood after three iterations on random sessions", "em_log_likelihood", h, n,
                round(a, 6), round(b, 6), hidden=True, **F, **L))
    h, n = _sessions(rng, 8, 1000, 5000, 0.6, 0.3)
    t.append(fn("Follow-up: log-likelihood of long sessions", "em_log_likelihood", h, n, 0.58, 0.33, hidden=True, **F, **L))

    t += [
        fn("Follow-up: weighted, five sessions, one iteration", "em_two_coins_weighted", CLASSIC_H, CLASSIC_N, 0.6, 0.5, 0.5, 1,
           expected=_plain(CLASSIC_H, CLASSIC_N, 0.6, 0.5, 1, weight_a=0.5), **F, **T),
        fn("Follow-up: weighted, a lopsided start, two iterations", "em_two_coins_weighted", MIXED_H, MIXED_N, 0.7, 0.4, 0.2, 2,
           expected=_plain(MIXED_H, MIXED_N, 0.7, 0.4, 2, weight_a=0.2), **F, **T),
    ]
    h, n = _sessions(rng, 80, 15, 40, 0.8, 0.45, weight_a=0.25)
    t.append(fn("Follow-up: weighted, coin A is rare, 4 iterations", "em_two_coins_weighted", h, n, 0.7, 0.5, 0.5, 4,
                hidden=True, **F, **T))
    t.append(fn("Follow-up: weighted, one coin fades out", "em_two_coins_weighted", [4000, 3900, 4100], [5000] * 3,
                0.8, 0.2, 0.5, 3, hidden=True, **F, **T))
    h, n = _sessions(rng, 15, 1200, 3000, 0.4, 0.6, weight_a=0.7)
    t.append(fn("Follow-up: weighted, long sessions, 5 iterations", "em_two_coins_weighted", h, n, 0.45, 0.55, 0.5, 5,
                hidden=True, **F, **T))
    return t
