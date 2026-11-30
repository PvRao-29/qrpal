"""Independent oracle for compensated-sum: the exact sum of the doubles in rational arithmetic, accumulated with
integers over the common denominator 2^1074 (every double is an integer multiple of 2^-1074), then rounded once.

The three summation functions are graded against the exact sum (to the test's tolerance), which is what they are
meant to approximate; summation_errors replays the plain loop and Kahan's loop as specified and subtracts the
integer-exact sum."""
SCALE = 2 ** 1074


def _int(x):
    n, d = float(x).as_integer_ratio()
    return n * (SCALE // d)


def _exact(xs):
    return sum(_int(x) for x in xs)


def _float(k):
    return k / SCALE                   # int / int is correctly rounded in Python


def kahan_sum(xs):
    return _float(_exact(xs))


def pairwise_sum(xs):
    return _float(_exact(xs))


def neumaier_sum(xs):
    return _float(_exact(xs))


def summation_errors(xs):
    e = _exact(xs)
    naive = 0.0
    for x in xs:
        naive += x
    s, c = 0.0, 0.0
    for x in xs:
        y = x - c
        t = s + y
        c = (t - s) - y
        s = t
    return [_float(_int(naive) - e), _float(_int(s) - e)]


def check(ref):
    """Kahan's compensation is exact: on random positive data the computed sum is within one ulp of the exact sum."""
    import math
    import random
    rng = random.Random(5)
    fails = []
    for _ in range(30):
        xs = [rng.uniform(0, 1) * 10 ** rng.randint(-5, 5) for _ in range(rng.randint(1, 3000))]
        got, want = ref["kahan_sum"](xs), _float(_exact(xs))
        if abs(got - want) > 2 * math.ulp(want):
            fails.append(f"kahan_sum is {abs(got - want) / math.ulp(want):.1f} ulps from the exact sum")
            break
    return fails
