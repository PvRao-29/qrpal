"""Tests for the single-producer, single-consumer queue.

Part 1 drives the queue from one thread. Every expected value is pinned: the small cases are written out by hand,
the random ones come from model() below, a collections.deque with a size limit that shares nothing with the
counter arithmetic of solution.cpp.

Part 2 calls stress(n, capacity), which lives in driver.cpp: a real producer thread pushes 1, 2, ..., n through the
queue to a real consumer thread, which returns [count, sum, in_order]. A correct queue gives exactly
[n, n(n+1)/2, true] on every run, however the two threads are scheduled, so that value is pinned.
"""
import random
from collections import deque

from engine.spec import cls, fn


def model(capacity, ops):
    """What a correct SpscQueue(capacity) returns for each [method, args] in ops, called from one thread."""
    q, out = deque(), []
    for method, args in ops:
        if method == "try_push":
            ok = len(q) < capacity
            if ok:
                q.append(args[0])
            out.append(ok)
        elif method == "try_pop":
            out.append(q.popleft() if q else None)
        elif method == "size":
            out.append(len(q))
        elif method == "empty":
            out.append(len(q) == 0)
        elif method == "capacity":
            out.append(capacity)
        else:
            raise ValueError(method)
    return out


def script(name, capacity, steps, **kw):
    """A test written out by hand: steps are (method, args, expected result)."""
    ops = [[m, a] for m, a, _ in steps]
    expected = [e for _, _, e in steps]
    assert model(capacity, ops) == expected, f"{name}: the hand-written answers and the model disagree"
    return cls(name, "SpscQueue", [capacity], ops, expected=expected, **kw)


def modelled(name, capacity, ops, **kw):
    return cls(name, "SpscQueue", [capacity], ops, expected=model(capacity, ops), **kw)


def random_ops(rng, n, capacity):
    """n random calls, leaning towards pushes and then towards pops in turns, so the queue keeps hitting both
    full and empty."""
    ops = []
    for k in range(n):
        filling = (k // (3 * capacity + 5)) % 2 == 0
        if rng.random() < (0.65 if filling else 0.25):
            ops.append(["try_push", [rng.randint(-10**15, 10**15)]])
        else:
            ops.append([rng.choice(["try_pop", "try_pop", "size", "empty"]), []])
    return ops


def stress(name, n, capacity, **kw):
    return fn(name, "stress", n, capacity, expected=[n, n * (n + 1) // 2, True], tag="Part 2", **kw)


def tests():
    rng = random.Random(12)
    return [
        script("Push, pop, size, empty", 4, [
            ("empty", [], True), ("capacity", [], 4), ("try_push", [10], True), ("try_push", [20], True),
            ("size", [], 2), ("empty", [], False), ("try_pop", [], 10), ("try_pop", [], 20), ("try_pop", [], None),
            ("empty", [], True)]),
        script("It holds exactly capacity values", 4, [
            ("try_push", [1], True), ("try_push", [2], True), ("try_push", [3], True), ("try_push", [4], True),
            ("size", [], 4), ("try_push", [5], False), ("size", [], 4), ("try_pop", [], 1), ("try_push", [5], True),
            ("try_push", [6], False), ("try_pop", [], 2), ("try_pop", [], 3), ("try_pop", [], 4), ("try_pop", [], 5),
            ("try_pop", [], None)]),
        script("Wrap-around: the counters keep growing, the slots are reused", 2, [
            ("try_push", [1], True), ("try_push", [2], True), ("try_pop", [], 1), ("try_push", [3], True),
            ("try_pop", [], 2), ("try_push", [4], True), ("try_pop", [], 3), ("try_pop", [], 4),
            ("try_push", [5], True), ("try_push", [6], True), ("try_push", [7], False), ("size", [], 2),
            ("try_pop", [], 5), ("try_pop", [], 6), ("try_pop", [], None)]),
        script("Capacity 1", 1, [
            ("capacity", [], 1), ("try_push", [7], True), ("try_push", [8], False), ("size", [], 1),
            ("try_pop", [], 7), ("try_pop", [], None), ("try_push", [9], True), ("try_pop", [], 9),
            ("empty", [], True)]),
        script("Negative and 64-bit values", 2, [
            ("try_push", [-1], True), ("try_push", [-9223372036854775807], True), ("try_pop", [], -1),
            ("try_push", [9223372036854775807], True), ("try_pop", [], -9223372036854775807),
            ("try_pop", [], 9223372036854775807), ("try_pop", [], None)]),
        modelled("Random calls, capacity 8", 8, random_ops(rng, 4000, 8), hidden=True),
        modelled("Random calls, capacity 1", 1, random_ops(rng, 2000, 1), hidden=True),
        modelled("Random calls, capacity 1024", 1024, random_ops(rng, 8000, 1024), hidden=True),
        modelled("Many laps around a 4-slot queue", 4,
                 [op for i in range(4000) for op in (["try_push", [i]], ["try_push", [-i]], ["try_pop", []],
                                                     ["try_pop", []], ["size", []])], hidden=True),

        stress("Two threads: 100000 values through 1024 slots", 100_000, 1024),
        stress("Two threads: 20000 values through 1 slot", 20_000, 1),
        stress("Two threads: 300000 values through 2 slots", 300_000, 2, hidden=True),
        stress("Two threads: 1000000 values through 64 slots", 1_000_000, 64, hidden=True),
        stress("Two threads: 2000000 values through 4096 slots", 2_000_000, 4096, hidden=True),
        stress("Two threads: 100000 values through 1 slot", 100_000, 1, hidden=True),
    ]
