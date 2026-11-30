import random
from fractions import Fraction
from engine.spec import fn

T = {"rtol": 1e-9}
F1 = {"tag": "Follow-up 1"}
F2 = {"tag": "Follow-up 2"}


def _tape(rng, n):
    """n trade ids and n uniforms in [0, 1)."""
    return [rng.randint(100000, 999999) for _ in range(n)], [rng.random() for _ in range(n)]


def _harmonic_tail(n, k):
    """k * (1/(k+1) + ... + 1/n), exactly, as a float."""
    return float(k * sum(Fraction(1, j) for j in range(k + 1, n + 1)))


def tests():
    rng = random.Random(808)
    t = [
        # c overwrites slot 1, d overwrites slot 1 again, e draws 3 (not a slot), f overwrites slot 0
        fn("Statement example", "reservoir", ["a", "b", "c", "d", "e", "f"], 2, [0.9, 0.1, 0.5, 0.3, 0.7, 0.05],
           expected=["f", "d"]),
        fn("Fewer items than slots", "reservoir", [7, 8], 5, [0.3, 0.6], expected=[7, 8]),
        fn("Exactly k items", "reservoir", [7, 8, 9], 3, [0.3, 0.6, 0.0], expected=[7, 8, 9]),
        fn("Empty stream", "reservoir", [], 3, [], expected=[]),
        # one slot: item i replaces it when u < 1/(i + 1):  0.4 < 1/2 yes, 0.4 < 1/3 no, 0.2 < 1/4 yes
        fn("One slot (the one-photo camera)", "reservoir", [11, 22, 33, 44], 1, [0.0, 0.4, 0.4, 0.2], expected=[44]),
        fn("A uniform of zero always lands in slot 0", "reservoir", [1, 2, 3, 4, 5], 2, [0.0, 0.0, 0.0, 0.0, 0.0],
           expected=[5, 2]),
        fn("Large uniforms never land in a slot", "reservoir", [1, 2, 3, 4, 5], 2, [0.99, 0.99, 0.99, 0.99, 0.99],
           expected=[1, 2]),
    ]
    for i, (n, k) in enumerate([(40, 3), (2000, 10)]):
        stream, uniforms = _tape(rng, n)
        t.append(fn(f"Random tape #{i + 1}", "reservoir", stream, k, uniforms, hidden=True))
    stream, uniforms = _tape(rng, 100000)
    t.append(fn("A long tape, 50 slots", "reservoir", stream, 50, uniforms, hidden=True))

    t += [
        fn("Follow-up 1: an early item", "inclusion_probability", 10, 3, 0, expected=0.3, **F1, **T),
        fn("Follow-up 1: the last item", "inclusion_probability", 10, 3, 9, expected=0.3, **F1, **T),
        fn("Follow-up 1: one slot, five items", "inclusion_probability", 5, 1, 2, expected=0.2, **F1, **T),
        fn("Follow-up 1: the stream fits in the slots", "inclusion_probability", 3, 5, 1, expected=1.0, **F1, **T),
    ]
    for i in range(2):
        n = rng.randint(50, 10**6)
        k = rng.randint(1, 40)
        t.append(fn(f"Follow-up 1: random stream #{i + 1}", "inclusion_probability", n, k, rng.randrange(n),
                    expected=k / n, hidden=True, **F1, **T))

    t += [
        fn("Follow-up 2: one slot, four items", "expected_replacements", 4, 1, expected=13 / 12, **F2, **T),
        fn("Follow-up 2: two slots, six items", "expected_replacements", 6, 2, expected=1.9, **F2, **T),
        fn("Follow-up 2: the stream fits in the slots", "expected_replacements", 3, 5, expected=0.0, **F2, **T),
        fn("Follow-up 2: ten slots, a hundred items", "expected_replacements", 100, 10,
           expected=_harmonic_tail(100, 10), **F2, **T),
    ]
    for i, (n, k) in enumerate([(5000, 7), (20000, 100), (3000, 2999)]):
        t.append(fn(f"Follow-up 2: random stream #{i + 1}", "expected_replacements", n, k,
                    expected=_harmonic_tail(n, k), hidden=True, **F2, **T))
    return t


def scale(n):
    rng = random.Random(n)
    stream, uniforms = _tape(rng, n)
    return fn(f"n={n}", "reservoir", stream, 16, uniforms)


# max_single: the profiler stops growing n once a single run takes this many seconds, so a solution in a worse
# complexity class is cut off after a few sizes instead of running into the time limit.
SCALE = {"sizes": [2000, 4000, 8000, 16000, 32000, 64000, 128000], "label": "n = len(stream), k = 16",
         "per_op": False, "max_single": 0.25}
