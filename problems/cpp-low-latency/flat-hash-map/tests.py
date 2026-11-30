"""Tests for the flat hash map.

Every expected value is pinned. The small cases are written out by hand; the random ones come from model() below,
a Python dict with the same capacity rule, which shares nothing with the probing, tombstones and rebuilds of
solution.cpp. So validation checks the C++ reference against an independent implementation.
"""
import random

from engine.spec import cls


def model(capacity, ops):
    """What a correct FlatMap(capacity) returns for each [method, args] in ops."""
    d, out = {}, []
    for method, args in ops:
        if method == "insert":
            key, value = args
            ok = key in d or len(d) < capacity // 2
            if ok:
                d[key] = value
            out.append(ok)
        elif method == "find":
            out.append(d.get(args[0]))
        elif method == "erase":
            out.append(d.pop(args[0], None) is not None)
        elif method == "size":
            out.append(len(d))
        else:
            raise ValueError(method)
    return out


def script(name, capacity, steps, **kw):
    """A test written out by hand: steps are (method, args, expected result)."""
    ops = [[m, a] for m, a, _ in steps]
    expected = [e for _, _, e in steps]
    assert model(capacity, ops) == expected, f"{name}: the hand-written answers and the model disagree"
    return cls(name, "FlatMap", [capacity], ops, expected=expected, **kw)


def modelled(name, capacity, ops, **kw):
    return cls(name, "FlatMap", [capacity], ops, expected=model(capacity, ops), **kw)


def random_ops(rng, n, capacity, keys):
    """n random calls on keys drawn from `keys`. The mix leans towards inserts, then towards erases, in turns, so
    the map keeps running into both "full" and "empty", and erased keys come back (tombstone reuse)."""
    ops = []
    for k in range(n):
        filling = (k // (2 * capacity + 7)) % 2 == 0
        r = rng.random()
        key = rng.choice(keys)
        if r < (0.45 if filling else 0.15):
            ops.append(["insert", [key, rng.randint(-10**12, 10**12)]])
        elif r < 0.6:
            ops.append(["erase", [key]])
        elif r < 0.95:
            ops.append(["find", [key]])
        else:
            ops.append(["size", []])
    return ops


def churn_ops(rng, n, live, key_of):
    """Order flow: `live` orders rest at any time; each step a new order arrives, the oldest leaves, and an id is
    looked up: a resting order on odd steps, an id that was never used on even steps (every key_of(i) here is
    even, so key_of(i) + 1 never is one). key_of(i) is the id of the i-th order."""
    ops = [["insert", [key_of(i), i]] for i in range(live)]
    for i in range(n):
        ops.append(["insert", [key_of(live + i), live + i]])
        ops.append(["erase", [key_of(i)]])
        ops.append(["find", [key_of(i + 1 + rng.randrange(live)) if i % 2 else key_of(i) + 1]])
    ops.append(["size", []])
    return ops


def tests():
    rng = random.Random(31)
    return [
        script("Insert, find, overwrite", 8, [
            ("insert", [1001, 50], True), ("insert", [1002, 75], True), ("find", [1001], 50),
            ("find", [1002], 75), ("find", [1003], None), ("insert", [1001, 60], True), ("find", [1001], 60),
            ("size", [], 2)]),
        script("Erase", 8, [
            ("insert", [1001, 50], True), ("insert", [1002, 75], True), ("erase", [1002], True),
            ("erase", [1002], False), ("find", [1002], None), ("find", [1001], 50), ("size", [], 1),
            ("erase", [42], False), ("insert", [1002, 80], True), ("find", [1002], 80), ("size", [], 2)]),
        script("Full at capacity / 2", 8, [
            ("insert", [1001, 50], True), ("insert", [0, -5], True), ("insert", [7, 1], True),
            ("insert", [8, 2], True), ("size", [], 4), ("insert", [9, 3], False), ("find", [9], None),
            ("size", [], 4), ("insert", [7, 10], True), ("find", [7], 10), ("erase", [8], True),
            ("insert", [9, 3], True), ("insert", [8, 2], False), ("size", [], 4)]),
        script("Key 0 is an ordinary key", 4, [
            ("find", [0], None), ("erase", [0], False), ("insert", [0, 0], True), ("find", [0], 0),
            ("size", [], 1), ("insert", [0, -7], True), ("find", [0], -7), ("erase", [0], True),
            ("find", [0], None), ("size", [], 0), ("insert", [0, 3], True), ("find", [0], 3)]),
        script("Capacity 2 holds one key", 2, [
            ("insert", [5, 1], True), ("insert", [6, 2], False), ("find", [6], None), ("insert", [5, 9], True),
            ("erase", [5], True), ("insert", [6, 2], True), ("find", [5], None), ("find", [6], 2),
            ("erase", [6], True), ("insert", [5, 4], True), ("size", [], 1)]),
        modelled("Many erases and re-inserts in a small table", 8, random_ops(rng, 400, 8, list(range(12)))),
        modelled("Random calls, capacity 8", 8, random_ops(rng, 5000, 8, list(range(16))), hidden=True),
        modelled("Random calls, capacity 2", 2, random_ops(rng, 2000, 2, [0, 1, 2, 3]), hidden=True),
        modelled("Random calls, capacity 64, 64-bit keys", 64,
                 random_ops(rng, 8000, 64, [rng.randrange(1 << 63) for _ in range(90)]), hidden=True),
        modelled("Random calls, capacity 1024", 1024, random_ops(rng, 15000, 1024, list(range(0, 3000, 3))),
                 hidden=True),
        modelled("Churn: consecutive even ids", 1 << 12, churn_ops(rng, 20000, 1500, lambda i: 2 * i + 10**9),
                 hidden=True),
        modelled("Churn: ids that are multiples of 2^20", 1 << 12, churn_ops(rng, 8000, 1000, lambda i: i << 20),
                 hidden=True),
        modelled("Long churn near the load limit", 1 << 15, churn_ops(rng, 20000, 15000, lambda i: 2 * i * 7919),
                 hidden=True),
    ]


def scale(n):
    """Order flow: a table of n / 8 slots with n / 32 orders resting, then n steps of insert-new, erase-oldest
    and one find. The ids are multiples of 2^20, as when a counter is shifted left.

    The capacity grows with n on purpose: a linear scan and a hash that ignores the high bits do work
    proportional to the number of keys on every call, and a table that never cleans its tombstones ends up
    scanning all of its slots on every miss. Only a growing table makes that visible. The steps outnumber the
    slots 8 to 1, which is what lets tombstones pile up, as they do over a trading day."""
    rng = random.Random(n)
    return cls(f"n={n}", "FlatMap", [n // 8], churn_ops(rng, n, n // 32, lambda i: i << 20))


SCALE = {"sizes": [8192, 16384, 32768, 65536, 131072, 262144],
         "label": "n = operations (capacity n/8, n/32 keys resting, n insert + erase + find)", "per_op": True,
         "max_single": 0.25}
