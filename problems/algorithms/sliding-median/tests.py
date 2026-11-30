import random
from engine.spec import fn

T = {"rtol": 1e-9}
F = {"tag": "Follow-up"}

XS = [5.0, 2.0, 8.0, 3.0, 9.0, 1.0]


def _spread(rng, n, decimals=2):
    """A noisy mean-reverting series (think of a quoted spread) with occasional spikes."""
    out, x = [], 0.0
    for _ in range(n):
        x = 0.9 * x + rng.gauss(0, 1)
        out.append(round(10 + x + (25 if rng.random() < 0.01 else 0), decimals))
    return out


def _brute_median(xs, window):
    out = []
    for i in range(len(xs) - window + 1):
        s = sorted(xs[i:i + window])
        out.append(float(s[window // 2]) if window % 2 else (s[window // 2 - 1] + s[window // 2]) / 2)
    return out


def _brute_quantile(xs, window, q):
    k = int(q * (window - 1))
    return [sorted(xs[i:i + window])[k] for i in range(len(xs) - window + 1)]


def tests():
    rng = random.Random(1212)
    heavy = []    # the large timing tests go last, so a slow solution still gets a verdict on the rest
    t = [
        fn("Statement example, odd window", "sliding_median", XS, 3, expected=[5.0, 3.0, 8.0, 3.0], **T),
        fn("Statement example, even window", "sliding_median", XS, 4, expected=[4.0, 5.5, 5.5], **T),
        fn("Window of one", "sliding_median", [3.0, 1.0, 2.0], 1, expected=[3.0, 1.0, 2.0], **T),
        fn("Window as long as the series", "sliding_median", [3.0, 1.0, 2.0, 10.0], 4, expected=[2.5], **T),
        fn("Window longer than the series", "sliding_median", [3.0, 1.0], 3, expected=[]),
        fn("Repeated values entering and leaving", "sliding_median", [2.0, 2.0, 2.0, 1.0, 2.0, 2.0, 3.0, 3.0], 3,
           expected=[2.0, 2.0, 2.0, 2.0, 2.0, 3.0], **T),
        fn("A spike does not move the median", "sliding_median", [10.0, 10.1, 500.0, 10.2, 10.1, 10.3], 3,
           expected=[10.1, 10.2, 10.2, 10.2], **T),
        fn("Rising series", "sliding_median", [1.0, 2.0, 3.0, 4.0, 5.0, 6.0], 4, expected=[2.5, 3.5, 4.5], **T),
    ]
    # hidden: small and medium cases pinned by sorting every window (independent of the reference)
    for i, (n, w, dec) in enumerate([(120, 5, 1), (400, 12, 0), (6000, 101, 2)]):
        xs = _spread(rng, n, dec)
        t.append(fn(f"Random series #{i + 1} (window {w})", "sliding_median", xs, w, expected=_brute_median(xs, w),
                    hidden=True, **T))
    xs = [round(100 + 0.05 * i + rng.uniform(0, 2), 2) for i in range(60000)]
    t.append(fn("A long climb, window 400", "sliding_median", xs, 400, hidden=True, **T))
    heavy.append(fn("120,000 ticks, window 20,001 (needs O(log window) per step)", "sliding_median",
                _spread(rng, 120000), 20001, hidden=True, **T))

    t += [
        fn("Follow-up: statement example", "sliding_quantile", XS, 5, 0.75, expected=[8.0, 8.0], **F, **T),
        fn("Follow-up: q = 0 is the rolling minimum", "sliding_quantile", XS, 3, 0.0, expected=[2.0, 2.0, 3.0, 1.0],
           **F, **T),
        fn("Follow-up: q = 1 is the rolling maximum", "sliding_quantile", XS, 3, 1.0, expected=[8.0, 8.0, 9.0, 9.0],
           **F, **T),
        fn("Follow-up: q = 0.5 on an even window is the lower middle", "sliding_quantile", XS, 4, 0.5,
           expected=[3.0, 3.0, 3.0], **F, **T),
        fn("Follow-up: window longer than the series", "sliding_quantile", [1.0, 2.0], 5, 0.9, expected=[], **F),
    ]
    for i, (n, w, q, dec) in enumerate([(150, 7, 0.9, 1), (500, 20, 0.25, 0), (5000, 250, 0.99, 2)]):
        xs = _spread(rng, n, dec)
        t.append(fn(f"Follow-up: random series #{i + 1} (window {w}, q = {q})", "sliding_quantile", xs, w, q,
                    expected=_brute_quantile(xs, w, q), hidden=True, **F, **T))
    heavy.append(fn("Follow-up: 100,000 ticks, window 20,000, q = 0.9", "sliding_quantile", _spread(rng, 100000), 20000,
                0.9, hidden=True, **F, **T))
    return t + heavy


def scale(n):
    rng = random.Random(n)
    return fn(f"n={n}", "sliding_median", _spread(rng, n), n // 2)


# max_single: the profiler stops growing n once a single run takes this many seconds, so a solution in a worse
# complexity class is cut off after a few sizes instead of running into the time limit.
SCALE = {"sizes": [1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000], "label": "n = len(xs), window = n // 2",
         "per_op": False, "max_single": 0.25}
