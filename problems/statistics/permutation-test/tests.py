import itertools
import random
from fractions import Fraction
from engine.spec import fn

T = {"rtol": 1e-9, "atol": 0.0}        # p-values can be tiny and are never zero: relative tolerance only


def _brute(a, b):
    """[one-sided, two-sided] by listing every relabeling with exact fractions (independent of solution.py).
    Only usable for small samples."""
    pooled = list(a) + list(b)
    n_a, n = len(a), len(a) + len(b)
    total = sum(pooled)

    def diff(s):
        return Fraction(s, n_a) - Fraction(total - s, n - n_a)

    obs = diff(sum(a))
    one = two = count = 0
    for idx in itertools.combinations(range(n), n_a):
        d = diff(sum(pooled[i] for i in idx))
        count += 1
        one += d >= obs
        two += abs(d) >= abs(obs)
    return [one / count, two / count]


def _sample(rng, n, lo, hi):
    return [rng.randint(lo, hi) for _ in range(n)]


def tests():
    rng = random.Random(6706)
    mixed_a, mixed_b = [3, -4, 7, 0, 5, -1, 9, 2], [-6, 1, -3, 4, -8, 0, 2, -5, 1]
    skew_a, skew_b = [1, 2, 0, 18], [0, 1, 1, 2, 0, 3, 1, 0, 2]
    t = [
        fn("Two against three", "perm_p_value", [6, 11], [0, 2, 8], expected=0.2, **T),
        fn("Complete separation, three against three", "perm_p_value", [10, 11, 12], [1, 2, 3], expected=0.05, **T),
        fn("The wrong way round", "perm_p_value", [1, 2, 3], [10, 11, 12], expected=1.0, **T),
        fn("Identical samples", "perm_p_value", [1, 2], [1, 2], expected=5 / 6, **T),
        fn("Every value the same", "perm_p_value", [4, 4, 4], [4, 4], expected=1.0, **T),
        fn("Eight against nine, negative values", "perm_p_value", mixed_a, mixed_b, expected=_brute(mixed_a, mixed_b)[0], **T),
    ]
    a, b = _sample(rng, 7, -6, 9), _sample(rng, 8, -9, 6)
    t.append(fn("Seven against eight", "perm_p_value", a, b, expected=_brute(a, b)[0], hidden=True, **T))
    for name, na, nb, ra, rb in (("Twenty against twenty-five", 20, 25, (-18, 20), (-20, 18)),
                                 ("Thirty against thirty", 30, 30, (-19, 20), (-20, 19)),
                                 ("A strong effect, fifteen against fifteen", 15, 15, (-2, 20), (-20, 6)),
                                 ("A strong effect, thirty against eighteen", 30, 18, (-5, 20), (-20, 8))):
        t.append(fn(name, "perm_p_value", _sample(rng, na, *ra), _sample(rng, nb, *rb), hidden=True, **T))
    tiny = random.Random(7)                 # p is about 2.6e-11: one minus the lower tail in floating point is off by 1e-6
    t.append(fn("A very strong effect, twenty-four against twenty-two", "perm_p_value", _sample(tiny, 24, 3, 20),
                _sample(tiny, 22, -20, 9), hidden=True, **T))

    F = {"tag": "Follow-up"}
    t += [
        fn("Follow-up: two against three", "perm_p_value_two_sided", [6, 11], [0, 2, 8], expected=0.3, **F, **T),
        fn("Follow-up: one against four, the mirror image ties", "perm_p_value_two_sided", [5], [1, 2, 3, 4],
           expected=0.4, **F, **T),
        fn("Follow-up: skewed data, four against nine", "perm_p_value_two_sided", skew_a, skew_b,
           expected=_brute(skew_a, skew_b)[1], **F, **T),
        fn("Follow-up: a tie that floating-point means miss", "perm_p_value_two_sided", [7, 6, 7], [4, 2, 8, 1],
           expected=8 / 35, **F, **T),
    ]
    a, b = _sample(rng, 6, -9, 9), _sample(rng, 6, -9, 9)
    t.append(fn("Follow-up: six against six", "perm_p_value_two_sided", a, b, expected=_brute(a, b)[1], hidden=True, **F, **T))
    skew = lambda n: [rng.choice([0, 0, 0, 1, 1, 2, 3, rng.randint(10, 40)]) for _ in range(n)]
    for name, a, b in (("Follow-up: thirteen against thirteen", _sample(rng, 13, -10, 14), _sample(rng, 13, -14, 10)),
                       ("Follow-up: skewed, nine against thirty", skew(9), skew(30)),
                       ("Follow-up: thirty against twenty-seven", _sample(rng, 30, -18, 20), _sample(rng, 27, -20, 17))):
        t.append(fn(name, "perm_p_value_two_sided", a, b, hidden=True, **F, **T))
    return t


def scale(n):
    return fn(f"n={n}", "perm_p_value", [(7 * i + 3) % 11 for i in range(n)], [(5 * i + 1) % 11 for i in range(n)])


SCALE = {"sizes": [4, 6, 8, 12, 16, 24, 32], "label": "n = values per group (values in 0..10)"}
