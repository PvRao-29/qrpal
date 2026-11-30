"""Tests for the token bucket.

Every expected value is pinned. The small cases are written out by hand; the random ones come from model() below,
which keeps the level as an exact fractions.Fraction of a token and uses Python's unbounded integers, so it shares
nothing with the nano-token unit and the overflow clamps of solution.cpp. Validation therefore checks the C++
reference against an independent implementation.
"""
import math
import random
from fractions import Fraction

from engine.spec import cls

NS = 10**9


def model(capacity, rate, ops):
    """What a correct TokenBucket(capacity, rate) returns for each [method, args] in ops."""
    level, last, out = Fraction(capacity), 0, []

    def refill(now):
        nonlocal level, last
        assert now >= last, "times must not decrease"
        level = min(Fraction(capacity), level + Fraction(rate * (now - last), NS))
        last = now

    for method, args in ops:
        refill(args[0])
        if method == "try_consume":
            tokens = args[1]
            ok = tokens <= level
            if ok:
                level -= tokens
            out.append(ok)
        elif method == "available":
            out.append(math.floor(level))
        elif method == "wait_ns":
            tokens = args[1]
            if tokens > capacity:
                out.append(None)
            else:
                # smallest whole d >= 0 with level + rate * d / 10^9 >= tokens (the cap is >= tokens)
                out.append(max(0, math.ceil((tokens - level) * NS / rate)))
        else:
            raise ValueError(method)
    return out


def script(name, capacity, rate, steps, **kw):
    """A test written out by hand: steps are (method, args, expected result)."""
    ops = [[m, a] for m, a, _ in steps]
    expected = [e for _, _, e in steps]
    assert model(capacity, rate, ops) == expected, f"{name}: the hand-written answers and the model disagree"
    return cls(name, "TokenBucket", [capacity, rate], ops, expected=expected, **kw)


def modelled(name, capacity, rate, ops, **kw):
    return cls(name, "TokenBucket", [capacity, rate], ops, expected=model(capacity, rate, ops), **kw)


def random_ops(rng, n, capacity, rate, methods, t_max=10**18):
    """n random calls at non-decreasing times. Gaps are mostly short compared with the time to earn a token, so
    the bucket is often nearly empty, with now and then a long idle gap that fills it (and would overflow a
    naive rate * gap)."""
    t, ops = 0, []
    per_token = max(1, NS // rate)
    for _ in range(n):
        r = rng.random()
        if r < 0.15:
            gap = 0
        elif r < 0.9:
            gap = rng.randrange(1, 3 * per_token + 2)
        elif r < 0.98:
            gap = rng.randrange(1, NS * (capacity // rate + 2))
        else:
            gap = rng.randrange(1, 10**17)
        t = min(t_max, t + gap)
        method = rng.choice(methods)
        if rng.random() < 0.05:
            tokens = rng.choice([0, capacity, capacity + 1, 10**18])
        else:
            tokens = rng.randint(1, max(1, min(capacity, 4)))
        ops.append([method, [t] if method == "available" else [t, tokens]])
    return ops


def tests():
    rng = random.Random(53)
    ms = 10**6
    t = [
        script("A fractional refill: 3 tokens per second", 1, 3, [
            ("try_consume", [0, 1], True), ("try_consume", [333333333, 1], False),
            ("try_consume", [333333334, 1], True), ("try_consume", [333333334, 1], False)]),
        script("Ten refills of 0.1 make one token", 1, 1,
               [("try_consume", [0, 1], True)] + [("try_consume", [100 * ms * k, 1], False) for k in range(1, 10)]
               + [("try_consume", [1000 * ms, 1], True), ("try_consume", [1100 * ms, 1], False)]),
        script("A burst, then the sustained rate", 5, 2,
               [("try_consume", [0, 1], True)] * 5 + [
                   ("try_consume", [0, 1], False), ("try_consume", [500 * ms, 1], True),
                   ("try_consume", [750 * ms, 1], False), ("try_consume", [1000 * ms, 1], True),
                   ("try_consume", [1000 * ms, 1], False), ("try_consume", [2000 * ms, 2], True)]),
        script("Capped at the capacity after an idle period", 5, 2, [
            ("try_consume", [0, 5], True), ("try_consume", [100 * NS, 6], False), ("try_consume", [100 * NS, 5], True),
            ("try_consume", [100 * NS, 1], False), ("try_consume", [100 * NS + 499999999, 1], False),
            ("try_consume", [100 * NS + 500 * ms, 1], True)]),
        script("Zero tokens, and more than the capacity", 10, 1, [
            ("try_consume", [0, 11], False), ("try_consume", [0, 10**18], False), ("try_consume", [0, 10], True),
            ("try_consume", [0, 0], True), ("try_consume", [0, 1], False), ("try_consume", [5 * NS, 10**18], False),
            ("try_consume", [5 * NS, 5], True)]),
        script("1 GB/s byte throttle idle for 10 s: rate * gap is 10^19", 10**6, 10**9, [
            ("try_consume", [0, 10**6], True), ("try_consume", [1000, 1001], False), ("try_consume", [1000, 1000], True),
            ("try_consume", [10 * NS, 10**6], True), ("try_consume", [10 * NS + 999999, 10**6], False),
            ("try_consume", [10 * NS + 1000000, 10**6], True)]),
        script("The largest values: 31 years idle at 10^9 per second", 10**9, 10**9, [
            ("try_consume", [0, 10**9], True), ("try_consume", [10**18, 10**9], True),
            ("try_consume", [10**18, 1], False)]),
        modelled("Random calls, 1 token per second", 3, 1, random_ops(rng, 300, 3, 1, ["try_consume"]), hidden=True),
        modelled("Random calls, 100 orders per second, burst 20", 20, 100,
                 random_ops(rng, 3000, 20, 100, ["try_consume"]), hidden=True),
        modelled("Random calls, odd rate 7 per second", 4, 7, random_ops(rng, 3000, 4, 7, ["try_consume"]),
                 hidden=True),
        modelled("Random calls, large rate and capacity", 10**9, 999999937,
                 random_ops(rng, 2000, 10**9, 999999937, ["try_consume"]), hidden=True),

        script("Follow-up: how long to wait", 1, 3, [
            ("try_consume", [0, 1], True), ("available", [0], 0), ("wait_ns", [0, 1], 333333334),
            ("wait_ns", [0, 2], None), ("wait_ns", [0, 0], 0), ("try_consume", [333333333, 1], False),
            ("wait_ns", [333333333, 1], 1), ("try_consume", [333333334, 1], True)], tag="Follow-up"),
        script("Follow-up: available rounds down", 5, 2, [
            ("try_consume", [0, 5], True), ("wait_ns", [0, 1], 500 * ms), ("wait_ns", [0, 5], 2500 * ms),
            ("available", [1200 * ms], 2), ("wait_ns", [1200 * ms, 3], 300 * ms), ("wait_ns", [1200 * ms, 2], 0),
            ("available", [10**6 * NS], 5), ("wait_ns", [10**6 * NS, 5], 0), ("wait_ns", [10**6 * NS, 6], None)],
            tag="Follow-up"),
        modelled("Follow-up: random calls, 3 per second", 2, 3,
                 random_ops(rng, 3000, 2, 3, ["try_consume", "available", "wait_ns"]), tag="Follow-up", hidden=True),
        modelled("Follow-up: random calls, 1000 per second, burst 50", 50, 1000,
                 random_ops(rng, 3000, 50, 1000, ["try_consume", "try_consume", "available", "wait_ns"]),
                 tag="Follow-up", hidden=True),
        modelled("Follow-up: random calls, large values", 10**9, 10**9 - 7,
                 random_ops(rng, 2000, 10**9, 10**9 - 7, ["try_consume", "available", "wait_ns"]),
                 tag="Follow-up", hidden=True),
    ]
    return t
