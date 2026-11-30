"""Tests for the log-latency histogram.

Every expected value is pinned from model() below, which keeps every recorded value in a list, sorts it, picks the
rank-th smallest, and finds the top of its bucket by reading the statement literally: write the value in binary,
keep the first s digits and set the rest to 1. No bucket indices, no shifts, no counters: it shares nothing with
the index arithmetic of solution.cpp, so validation checks the C++ reference against an independent model.
"""
import random

from engine.spec import cls

T = {"rtol": 1e-9}          # for tests that call mean(); every other answer is an integer and compared exactly


def bucket_top(v, s):
    """The largest value in v's bucket: v's binary digits with all but the first s replaced by 1."""
    digits = bin(v)[2:]
    return v if len(digits) <= s else int(digits[:s] + "1" * (len(digits) - s), 2)


def model(s, ops):
    values, ordered, out = [], None, []
    for method, args in ops:
        if method == "record":
            values.append(args[0])
            ordered = None
            out.append(None)
        elif method == "count":
            out.append(len(values))
        elif method == "max":
            out.append(max(values) if values else None)
        elif method == "percentile":
            if not values:
                out.append(None)
                continue
            if ordered is None:
                ordered = sorted(values)
            rank = max(1, -(-args[0] * len(values) // 10**6))      # exact ceiling in integers
            out.append(bucket_top(ordered[rank - 1], s))
        elif method == "mean":
            out.append(sum(values) / len(values) if values else None)
        elif method == "reset":
            values, ordered = [], None
            out.append(None)
        else:
            raise ValueError(method)
    return out


def script(name, s, steps, **kw):
    """A test written out by hand: steps are (method, args, expected result)."""
    ops = [[m, a] for m, a, _ in steps]
    expected = [e for _, _, e in steps]
    assert model(s, ops) == expected, f"{name}: the hand-written answers and the model disagree: {model(s, ops)}"
    return cls(name, "LatencyHistogram", [s], ops, expected=expected, **kw)


def modelled(name, s, ops, **kw):
    if any(m == "mean" for m, _ in ops):
        total = 0
        for m, a in ops:
            total = 0 if m == "reset" else total + (a[0] if m == "record" else 0)
            assert total < 1 << 63, f"{name}: the sum passes 2^63, which the statement rules out"
    return cls(name, "LatencyHistogram", [s], ops, expected=model(s, ops), **kw)


def latency(rng, huge=True):
    """A latency-like value: mostly a few microseconds, a fat tail, sometimes tiny, and (if huge) sometimes
    near 2^63. Streams that call mean() use huge=False, so that their sums stay below 2^63 as promised."""
    r = rng.random()
    if r < 0.05:
        return rng.randrange(16)
    if r < 0.08:
        return (1 << 63) - 1 - rng.randrange(1 << 40) if huge else rng.randrange(1 << 40)
    return int(rng.lognormvariate(8.0, 1.5 if r < 0.9 else 3.0))


PPM = [0, 1, 500000, 900000, 990000, 999000, 999900, 1000000]


def random_ops(rng, n, with_follow_up=False):
    ops = []
    for _ in range(n):
        r = rng.random()
        if r < 0.75:
            ops.append(["record", [latency(rng, huge=not with_follow_up)]])
        elif r < 0.9:
            ops.append(["percentile", [rng.choice(PPM) if rng.random() < 0.6 else rng.randint(0, 10**6)]])
        elif with_follow_up and r < 0.93:
            ops.append(["mean", []])
        elif with_follow_up and r < 0.935:
            ops.append(["reset", []])
        else:
            ops.append([rng.choice(["count", "max"]), []])
    return ops


def tests():
    rng = random.Random(11)
    example = [("record", [v], None) for v in (5, 9, 12, 13, 100, 1000)]
    t = [
        script("The example", 3, example + [
            ("count", [], 6), ("max", [], 1000), ("percentile", [0], 5), ("percentile", [500000], 13),
            ("percentile", [800000], 111), ("percentile", [1000000], 1023)]),
        script("Empty histogram", 3, [
            ("count", [], 0), ("max", [], None), ("percentile", [500000], None), ("percentile", [0], None)]),
        script("Small values are exact", 4, [
            ("record", [15], None), ("record", [0], None), ("record", [7], None), ("record", [1], None),
            ("percentile", [250000], 0), ("percentile", [500000], 1), ("percentile", [750000], 7),
            ("percentile", [1000000], 15), ("max", [], 15)]),
        script("Bucket edges with s = 3", 3, [
            ("record", [8], None), ("percentile", [1000000], 9), ("record", [16], None), ("record", [16], None),
            ("percentile", [1000000], 19), ("record", [31], None), ("percentile", [1000000], 31),
            ("percentile", [250000], 9), ("count", [], 4)]),
        script("s = 1: one bucket per power of two", 1, [
            ("record", [1], None), ("percentile", [1000000], 1), ("record", [2], None), ("percentile", [1000000], 3),
            ("record", [1000], None), ("percentile", [1000000], 1023), ("record", [1024], None),
            ("percentile", [1000000], 2047), ("percentile", [500000], 3)]),
        script("The rank rounds up", 5, [
            ("record", [100], None), ("record", [200], None), ("record", [300], None),
            ("percentile", [333333], 103), ("percentile", [333334], 207), ("percentile", [666667], 303),
            ("percentile", [1], 103)]),
        script("Values near 2^63", 7, [
            ("record", [(1 << 63) - 1], None), ("record", [1 << 62], None), ("percentile", [1000000], (1 << 63) - 1),
            ("percentile", [500000], (1 << 62) + (1 << 56) - 1), ("max", [], (1 << 63) - 1)]),
        script("Many equal values", 6, [("record", [123456789], None)] * 50 + [
            ("percentile", [0], 123731967), ("percentile", [999999], 123731967), ("count", [], 50)]),
        script("p99.9 of 1 to 1000 is the 999th value", 10, [("record", [v], None) for v in range(1, 1001)] + [
            ("percentile", [999000], 999), ("percentile", [999001], 1000), ("percentile", [998999], 999)]),
        modelled("Random stream, s = 7", 7, random_ops(rng, 3000), hidden=True),
        modelled("Random stream, s = 1", 1, random_ops(rng, 2000), hidden=True),
        modelled("Random stream, s = 10", 10, random_ops(rng, 3000), hidden=True),
        modelled("Every value from 0 to 4095, s = 4", 4,
                 [["record", [v]] for v in range(4096)] + [["percentile", [p]] for p in range(0, 10**6 + 1, 15625)],
                 hidden=True),
        modelled("A long stream: 100,000 values, s = 6", 6,
                 [["record", [latency(rng)]] for _ in range(100000)] + [["percentile", [p]] for p in PPM]
                 + [["count", []], ["max", []]], hidden=True),

        script("Follow-up: mean", 3, example + [("mean", [], 1139 / 6), ("percentile", [500000], 13)],
               tag="Follow-up", **T),
        script("Follow-up: mean of nothing", 3, [("mean", [], None)], tag="Follow-up", **T),
        script("Follow-up: reset", 3, example + [
            ("reset", [], None), ("count", [], 0), ("max", [], None), ("percentile", [500000], None),
            ("mean", [], None), ("record", [40], None), ("percentile", [1000000], 47), ("mean", [], 40.0),
            ("max", [], 40), ("count", [], 1)], tag="Follow-up", **T),
        modelled("Follow-up: random stream with resets, s = 5", 5, random_ops(rng, 4000, True),
                 tag="Follow-up", hidden=True, **T),
        modelled("Follow-up: random stream with resets, s = 8", 8, random_ops(rng, 4000, True),
                 tag="Follow-up", hidden=True, **T),
    ]
    return t


def scale(n):
    """n latencies, with a p99 query after every 64 of them, as a monitoring loop would ask. The histogram's
    memory is fixed; a solution that keeps the samples grows with n, and one that sorts them per query is
    quadratic."""
    rng = random.Random(n)
    ops = []
    for k in range(n):
        ops.append(["record", [int(rng.lognormvariate(8.0, 1.5))]])
        if k % 64 == 63:
            ops.append(["percentile", [990000]])
    return cls(f"n={n}", "LatencyHistogram", [6], ops)


SCALE = {"sizes": [4000, 8000, 16000, 32000, 64000, 128000, 256000],
         "label": "n = values recorded (a p99 query after every 64)", "per_op": True, "max_single": 0.25}
