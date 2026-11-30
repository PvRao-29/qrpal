"""Tests for the object pool.

Every expected value is pinned. The small cases are written out by hand; the random ones come from Model below, a
plain Python version of the rules in the statement (a list used as the LIFO free list, a list of generations, a
set of slots in use). It shares nothing with solution.cpp, so validation checks the C++ reference against an
independent implementation. The model also produces the handles the random tests pass back in, so that releases
hit live, stale and made-up handles in a known mix.
"""
import random

from engine.spec import cls

G = 1 << 32         # handle = generation * G + index


class Model:
    def __init__(self, capacity):
        self.cap = capacity
        self.gen = [0] * capacity
        self.value = [0] * capacity
        self.live = set()
        self.free = list(range(capacity - 1, -1, -1))   # top of the stack is the end: slot 0 first

    def valid(self, h):
        i, g = h % G, h // G
        return i < self.cap and i in self.live and self.gen[i] == g

    def call(self, method, args):
        if method == "acquire":
            if not self.free:
                return None
            i = self.free.pop()
            self.live.add(i)
            self.value[i] = 0
            return self.gen[i] * G + i
        if method == "release":
            h = args[0]
            if not self.valid(h):
                return False
            i = h % G
            self.live.discard(i)
            self.gen[i] += 1
            self.free.append(i)
            return True
        if method == "valid":
            return self.valid(args[0])
        if method == "in_use":
            return len(self.live)
        if method == "set":
            if not self.valid(args[0]):
                return False
            self.value[args[0] % G] = args[1]
            return True
        if method == "get":
            return self.value[args[0] % G] if self.valid(args[0]) else None
        raise ValueError(method)


def model(capacity, ops):
    m = Model(capacity)
    return [m.call(method, args) for method, args in ops]


def script(name, capacity, steps, **kw):
    """A test written out by hand: steps are (method, args, expected result)."""
    ops = [[m, a] for m, a, _ in steps]
    expected = [e for _, _, e in steps]
    assert model(capacity, ops) == expected, f"{name}: the hand-written answers and the model disagree"
    return cls(name, "ObjectPool", [capacity], ops, expected=expected, **kw)


def random_ops(rng, n, capacity, methods):
    """n random calls, built while running the model so that handle arguments are a known mix: live handles,
    stale ones (issued earlier, since released), and made-up ones (index out of range, future generation).
    Acquires and releases alternate in phases so the pool keeps running empty and full."""
    m, ops = Model(capacity), []
    issued, live = [], []
    for k in range(n):
        filling = (k // (2 * capacity + 3)) % 2 == 0
        method = rng.choice(methods)
        if method in ("acquire", "release"):
            method = "acquire" if rng.random() < (0.7 if filling else 0.3) else "release"
        if method == "acquire" or method == "in_use":
            args = []
        else:
            r = rng.random()
            if r < 0.6 and live:
                h = rng.choice(live)
            elif r < 0.85 and issued:
                h = rng.choice(issued)
            elif r < 0.93:
                h = rng.randrange(capacity, capacity + 5) + G * rng.randrange(3)
            else:
                h = rng.randrange(capacity) + G * rng.randrange(1, 4)
            args = [h, rng.randint(-10**12, 10**12)] if method == "set" else [h]
        out = m.call(method, args)
        if method == "acquire" and out is not None:
            issued.append(out)
            live.append(out)
        elif method == "release" and out:
            live.remove(args[0])
        ops.append([method, args])
    return ops


def modelled(name, capacity, ops, **kw):
    return cls(name, "ObjectPool", [capacity], ops, expected=model(capacity, ops), **kw)


PART_1 = ["acquire", "release", "valid", "in_use"]
ALL = PART_1 + ["set", "get", "get"]


def tests():
    rng = random.Random(41)
    return [
        script("Acquire, release, stale handle", 3, [
            ("acquire", [], 0), ("acquire", [], 1), ("release", [0], True), ("valid", [0], False),
            ("acquire", [], G), ("acquire", [], 2), ("acquire", [], None), ("release", [0], False),
            ("release", [G], True), ("release", [G], False), ("release", [7], False), ("in_use", [], 2)]),
        script("The free list is last in, first out", 4, [
            ("acquire", [], 0), ("acquire", [], 1), ("acquire", [], 2), ("release", [1], True),
            ("release", [0], True), ("in_use", [], 1), ("acquire", [], G), ("acquire", [], G + 1),
            ("acquire", [], 3), ("acquire", [], None), ("release", [2], True), ("acquire", [], G + 2),
            ("valid", [2], False), ("valid", [G + 2], True)]),
        script("Capacity 1: generations count releases", 1, [
            ("valid", [0], False), ("acquire", [], 0), ("acquire", [], None), ("valid", [0], True),
            ("release", [0], True), ("acquire", [], G), ("valid", [0], False), ("valid", [G], True),
            ("release", [G], True), ("in_use", [], 0), ("acquire", [], 2 * G), ("release", [G], False),
            ("in_use", [], 1)]),
        script("Made-up handles are refused", 3, [
            ("valid", [2], False), ("release", [2], False), ("acquire", [], 0), ("release", [3], False),
            ("release", [5 * G], False), ("release", [G - 1], False), ("valid", [G], False),
            ("release", [1 << 62], False), ("in_use", [], 1), ("release", [0], True), ("in_use", [], 0)]),
        modelled("Random calls, capacity 4", 4, random_ops(rng, 3000, 4, PART_1), hidden=True),
        modelled("Random calls, capacity 1", 1, random_ops(rng, 1000, 1, PART_1), hidden=True),
        modelled("Random calls, capacity 300", 300, random_ops(rng, 8000, 300, PART_1), hidden=True),
        modelled("Many generations of a few slots", 2,
                 [op for i in range(2500) for op in (["acquire", []], ["release", [i * G]], ["release", [i * G]])],
                 hidden=True),

        script("Follow-up: set and get", 2, [
            ("acquire", [], 0), ("get", [0], 0), ("set", [0, -42], True), ("get", [0], -42), ("acquire", [], 1),
            ("set", [1, 7], True), ("get", [1], 7), ("get", [0], -42), ("get", [2], None)], tag="Follow-up"),
        script("Follow-up: a stale handle cannot read or write", 2, [
            ("acquire", [], 0), ("set", [0, 99], True), ("release", [0], True), ("get", [0], None),
            ("set", [0, 5], False), ("acquire", [], G), ("get", [G], 0), ("set", [0, 5], False),
            ("get", [G], 0), ("set", [G, 6], True), ("get", [G], 6)], tag="Follow-up"),
        modelled("Follow-up: random calls, capacity 5", 5, random_ops(rng, 4000, 5, ALL), tag="Follow-up",
                 hidden=True),
        modelled("Follow-up: random calls, capacity 1000", 1000, random_ops(rng, 20000, 1000, ALL),
                 tag="Follow-up", hidden=True),
    ]


def scale(n):
    """A pool of n slots, all acquired, then n times: release a slot chosen at random and acquire again.
    With one free slot at a time, an acquire that scans for a free slot does work proportional to the
    capacity; the free-list stack does O(1). The capacity grows with n so that the difference shows."""
    rng = random.Random(n)
    m = Model(n)
    ops = [["acquire", []] for _ in range(n)]
    handles = [m.call("acquire", []) for _ in range(n)]
    for _ in range(n):
        k = rng.randrange(n)
        ops.append(["release", [handles[k]]])
        m.call("release", [handles[k]])
        ops.append(["acquire", []])
        handles[k] = m.call("acquire", [])
    return cls(f"n={n}", "ObjectPool", [n], ops)


SCALE = {"sizes": [1000, 2000, 4000, 8000, 16000, 32000, 64000],
         "label": "n = capacity (acquire all, then n release + acquire pairs)", "per_op": True,
         "max_single": 0.25}
