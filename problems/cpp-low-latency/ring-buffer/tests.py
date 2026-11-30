"""Tests for the ring buffer.

Every expected value is pinned. The small cases are written out by hand, step by step; the random ones come from
model() below, a queue on a collections.deque that shares nothing with the index arithmetic of solution.cpp. So
validation checks the C++ reference against an independent implementation instead of against itself.
"""
import random
from collections import deque

from engine.spec import cls


def model(capacity, ops):
    """What a correct RingBuffer(capacity) returns for each [method, args] in ops."""
    q, out = deque(), []
    for method, args in ops:
        if method == "push":
            ok = len(q) < capacity
            if ok:
                q.append(args[0])
            out.append(ok)
        elif method == "pop":
            out.append(q.popleft() if q else None)
        elif method == "size":
            out.append(len(q))
        elif method == "full":
            out.append(len(q) == capacity)
        elif method == "push_overwrite":
            if len(q) == capacity:
                q.popleft()
            q.append(args[0])
            out.append(None)                # a void method
        elif method == "at":
            out.append(q[args[0]] if args[0] < len(q) else None)
        else:
            raise ValueError(method)
    return out


def script(name, capacity, steps, **kw):
    """A test written out by hand: steps are (method, args, expected result)."""
    ops = [[m, a] for m, a, _ in steps]
    expected = [e for _, _, e in steps]
    assert model(capacity, ops) == expected, f"{name}: the hand-written answers and the model disagree"
    return cls(name, "RingBuffer", [capacity], ops, expected=expected, **kw)


def modelled(name, capacity, ops, **kw):
    return cls(name, "RingBuffer", [capacity], ops, expected=model(capacity, ops), **kw)


def random_ops(rng, n, capacity, methods):
    """n random calls. The mix leans towards pushes, then towards pops, in turns, so that the buffer keeps
    running into both of its limits: full and empty."""
    pushes = [m for m in methods if m.startswith("push")]
    others = [m for m in methods if not m.startswith("push")]
    ops = []
    for k in range(n):
        filling = (k // (3 * capacity + 5)) % 2 == 0
        method = rng.choice(pushes) if rng.random() < (0.65 if filling else 0.25) else rng.choice(others)
        if method.startswith("push"):
            ops.append([method, [rng.randint(-10**12, 10**12)]])
        elif method == "at":
            ops.append([method, [rng.randrange(capacity + 2)]])
        else:
            ops.append([method, []])
    return ops


PART_1 = ["push", "pop", "pop", "size", "full"]
ALL = PART_1 + ["push_overwrite", "push_overwrite", "at", "at"]


def tests():
    rng = random.Random(20)
    t = [
        script("Push, pop, size", 3, [
            ("size", [], 0), ("push", [10], True), ("push", [20], True), ("size", [], 2), ("full", [], False),
            ("pop", [], 10), ("pop", [], 20), ("size", [], 0)]),
        script("A full buffer rejects the push", 3, [
            ("push", [10], True), ("push", [20], True), ("push", [30], True), ("full", [], True),
            ("push", [40], False), ("size", [], 3), ("pop", [], 10), ("pop", [], 20), ("pop", [], 30)]),
        script("Wrap-around: freed slots are reused", 3, [
            ("push", [10], True), ("push", [20], True), ("push", [30], True), ("pop", [], 10),
            ("push", [40], True), ("full", [], True), ("pop", [], 20), ("pop", [], 30),
            ("push", [50], True), ("push", [60], True), ("size", [], 3),
            ("pop", [], 40), ("pop", [], 50), ("pop", [], 60), ("pop", [], None)]),
        script("Pop from an empty buffer", 2, [
            ("pop", [], None), ("size", [], 0), ("full", [], False), ("push", [5], True), ("pop", [], 5),
            ("pop", [], None), ("pop", [], None), ("push", [6], True), ("push", [7], True), ("pop", [], 6)]),
        script("Capacity 1", 1, [
            ("full", [], False), ("push", [7], True), ("full", [], True), ("push", [8], False), ("size", [], 1),
            ("pop", [], 7), ("pop", [], None), ("push", [9], True), ("pop", [], 9), ("size", [], 0)]),
        script("Negative and 64-bit values", 2, [
            ("push", [-1], True), ("push", [9007199254740993], True), ("pop", [], -1),
            ("push", [-9223372036854775807], True), ("pop", [], 9007199254740993),
            ("pop", [], -9223372036854775807), ("pop", [], None)]),
        modelled("Random calls, capacity 8", 8, random_ops(rng, 4000, 8, PART_1), hidden=True),
        modelled("Random calls, capacity 1", 1, random_ops(rng, 2000, 1, PART_1), hidden=True),
        modelled("Random calls, capacity 1000", 1000, random_ops(rng, 6000, 1000, PART_1), hidden=True),
        modelled("Many laps around a small buffer", 5,
                 [op for i in range(3000) for op in (["push", [i]], ["push", [-i]], ["pop", []], ["pop", []], ["size", []])][:9000],
                 hidden=True),

        script("Follow-up: overwrite drops the oldest", 3, [
            ("push_overwrite", [1], None), ("push_overwrite", [2], None), ("push_overwrite", [3], None),
            ("push_overwrite", [4], None), ("size", [], 3), ("at", [0], 2), ("at", [2], 4), ("at", [3], None),
            ("pop", [], 2), ("pop", [], 3), ("pop", [], 4), ("pop", [], None)], tag="Follow-up"),
        script("Follow-up: at() counts from the oldest value", 4, [
            ("at", [0], None), ("push", [10], True), ("push", [20], True), ("push", [30], True),
            ("at", [0], 10), ("at", [1], 20), ("at", [2], 30), ("at", [3], None),
            ("pop", [], 10), ("at", [0], 20), ("push", [40], True), ("push", [50], True),
            ("at", [3], 50), ("at", [4], None), ("size", [], 4)], tag="Follow-up"),
        script("Follow-up: push and push_overwrite mixed", 2, [
            ("push", [1], True), ("push", [2], True), ("push", [3], False), ("push_overwrite", [3], None),
            ("at", [0], 2), ("at", [1], 3), ("full", [], True), ("push", [4], False),
            ("pop", [], 2), ("push_overwrite", [5], None), ("pop", [], 3), ("pop", [], 5), ("pop", [], None)],
            tag="Follow-up"),
        script("Follow-up: overwrite with capacity 1", 1, [
            ("push_overwrite", [1], None), ("push_overwrite", [2], None), ("size", [], 1), ("at", [0], 2),
            ("at", [1], None), ("push_overwrite", [3], None), ("pop", [], 3), ("pop", [], None)], tag="Follow-up"),
        modelled("Follow-up: random calls, capacity 16", 16, random_ops(rng, 5000, 16, ALL), tag="Follow-up", hidden=True),
        modelled("Follow-up: random calls, capacity 3", 3, random_ops(rng, 3000, 3, ALL), tag="Follow-up", hidden=True),
        modelled("Follow-up: a long stream through a 64-slot window", 64,
                 [["push_overwrite", [rng.randint(-10**9, 10**9)]] for _ in range(5000)] + [["at", [i]] for i in range(66)],
                 tag="Follow-up", hidden=True),
    ]
    return t


def scale(n):
    """Fill a buffer of capacity n, then keep it full: n times, take the oldest out and put a new value in.
    The capacity grows with n on purpose. An implementation that shifts its elements on every pop does work
    proportional to the capacity, and only a growing capacity makes that visible."""
    ops = [["push", [i]] for i in range(n)]
    for i in range(n):
        ops.append(["pop", []])
        ops.append(["push", [n + i]])
    return cls(f"n={n}", "RingBuffer", [n], ops)


SCALE = {"sizes": [1000, 2000, 4000, 8000, 16000, 32000, 64000],
         "label": "n = capacity (fill it, then n pop + push pairs)", "per_op": True}
