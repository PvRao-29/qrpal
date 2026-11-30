import random
from fractions import Fraction
from engine.spec import cls

T = {"rtol": 1e-6}


def _exact(ops):
    """Replay the operations on a plain list with exact rational arithmetic (independent of solution.py)."""
    data, out = [], []
    for method, args in ops:
        if method == "add":
            data.append(Fraction(args[0]))
            out.append(None)
        elif method == "remove":
            data.remove(Fraction(args[0]))
            out.append(None)
        elif method == "mean":
            out.append(float(sum(data) / len(data)) if data else None)
        else:
            if len(data) < 2:
                out.append(None)
            else:
                m = sum(data) / len(data)
                out.append(float(sum((x - m) ** 2 for x in data) / (len(data) - 1)))
    return out


def _case(name, ops, **kw):
    return cls(name, "RunningStats", [], ops, expected=_exact(ops), **kw, **T)


def _adds(values):
    return [["add", [v]] for v in values]


Q = [["mean", []], ["variance", []]]


def _stream(rng, steps, draw, keep_at_least=0, p_remove=0.3, p_query=0.3):
    """Random adds and removes of live values, with queries sprinkled in."""
    ops, live = [], []
    for _ in range(steps):
        if len(live) > keep_at_least and rng.random() < p_remove:
            ops.append(["remove", [live.pop(rng.randrange(len(live)))]])
        else:
            x = draw()
            live.append(x)
            ops.append(["add", [x]])
        if rng.random() < p_query:
            ops += Q
    return ops + Q


def _window(rng, steps, width, draw):
    """A sliding window: add the new value, drop the oldest once the window is full."""
    ops, live = [], []
    for i in range(steps):
        x = draw()
        live.append(x)
        ops.append(["add", [x]])
        if len(live) > width:
            ops.append(["remove", [live.pop(0)]])
        if i % 7 == 0:
            ops += Q
    return ops + Q


def tests():
    rng = random.Random(606)
    big = 1e9
    t = [
        cls("Nothing added yet", "RunningStats", [], Q, expected=[None, None]),
        cls("One value", "RunningStats", [], _adds([4.2]) + Q, expected=[None, 4.2, None], **T),
        cls("Eight values", "RunningStats", [], _adds([2, 4, 4, 4, 5, 5, 7, 9]) + Q,
            expected=[None] * 8 + [5.0, 32 / 7], **T),
        cls("Add four, remove two", "RunningStats", [],
            _adds([1, 2, 3, 4]) + Q + [["remove", [4]]] + Q + [["remove", [1]]] + Q,
            expected=[None] * 4 + [2.5, 5 / 3, None, 2.0, 1.0, None, 2.5, 0.5], **T),
        cls("Empty it, then refill", "RunningStats", [],
            _adds([3, 5]) + [["remove", [3]]] + Q + [["remove", [5]]] + Q + _adds([10, 20]) + Q,
            expected=[None, None, None, 5.0, None, None, None, None, None, None, 15.0, 50.0], **T),
        _case("Duplicates", _adds([2.5, 2.5, 2.5]) + Q + [["remove", [2.5]]] + Q),
        _case("Negative and fractional values", _adds([-1.5, 0.25, 3.75, -2.0, 0.5]) + Q + [["remove", [3.75]]] + Q),
        cls("Large offset: four values near 1e9", "RunningStats", [],
            _adds([big + 4, big + 7, big + 13, big + 16]) + Q, expected=[None] * 4 + [big + 10, 30.0], **T),
        _case("Large offset: adds and removes near 1e9",
              _adds([big + 1.5, big + 23.25, big - 12.0, big + 40.75, big + 2.5, big - 31.0]) + Q
              + [["remove", [big - 12.0]], ["add", [big + 18.5]]] + Q),
    ]
    t.append(_case("Random stream #1", _stream(rng, 60, lambda: round(rng.uniform(-100, 100), 2)), hidden=True))
    t.append(_case("Random stream #2", _stream(rng, 200, lambda: round(rng.gauss(5, 2), 3)), hidden=True))
    t.append(_case("Sliding window of 20", _window(rng, 300, 20, lambda: round(rng.gauss(50, 10), 2)), hidden=True))
    t.append(_case("Large offset: random stream near 1e9",
                   _stream(rng, 80, lambda: big + round(rng.uniform(-500, 500), 2), keep_at_least=6), hidden=True))
    t.append(_case("Large offset: sliding window near 1e9",
                   _window(rng, 60, 12, lambda: big + round(rng.uniform(-500, 500), 2)), hidden=True))
    return t


def scale(n):
    ops = []
    for i in range(n):
        ops.append(["add", [float((i * 37) % 101)]])
        ops.append(["variance", []])
    return cls(f"n={n}", "RunningStats", [], ops)


SCALE = {"sizes": [1000, 2000, 4000, 8000, 16000, 32000], "label": "n = number of add + variance pairs", "per_op": True}
