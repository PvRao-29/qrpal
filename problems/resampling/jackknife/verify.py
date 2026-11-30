"""Independent oracle for the jackknife, in exact rational arithmetic (fractions.Fraction; the float inputs are
exact binary fractions). Leave-one-out values come from raw power sums, S_(i) = S - x_i and Q_(i) = Q - x_i^2,
with V_(i) = Q_(i)/(n - 1) - (S_(i)/(n - 1))^2: the textbook formula that cancels catastrophically in floating
point, but is exact here. The solution works with deviations and update formulas instead. Leave-one-out medians
are recomputed literally, by deleting the point from the sorted list. Only the final square root is in floats.

check() tests three exact identities on the reference (jackknife-corrected plug-in variance = s^2, jackknife se
of the mean = s / sqrt(n), and the two-valued leave-one-out median for even n: se = gap * sqrt(n - 1) / 2)."""
import math
from fractions import Fraction


def _median(s):
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def jackknife(xs, stat):
    n = len(xs)
    if n < 2:
        return None
    X = [Fraction(x) for x in xs]
    S, Q = sum(X), sum(x * x for x in X)
    if stat == "mean":
        theta, loo = S / n, [(S - x) / (n - 1) for x in X]
    elif stat == "plugin_variance":
        theta = Q / n - (S / n) ** 2
        loo = [(Q - x * x) / (n - 1) - ((S - x) / (n - 1)) ** 2 for x in X]
    elif stat == "mean_squared":
        theta, loo = (S / n) ** 2, [((S - x) / (n - 1)) ** 2 for x in X]
    elif stat == "median":
        s = sorted(X)
        theta = _median(s)
        loo = []
        for x in X:
            k = s.index(x)
            loo.append(_median(s[:k] + s[k + 1:]))
    else:
        raise ValueError(stat)
    mean_loo = sum(loo) / n
    bias = (n - 1) * (mean_loo - theta)
    var = Fraction(n - 1, n) * sum((v - mean_loo) ** 2 for v in loo)
    return [float(theta), float(bias), math.sqrt(var)]


def check(ref):
    import random
    rng = random.Random(5)
    fails = []
    for trial in range(30):
        n = rng.randint(2, 60)
        xs = [round(rng.gauss(rng.uniform(-5, 5), rng.uniform(0.1, 3)), 3) for _ in range(n)]
        X = [Fraction(x) for x in xs]
        m = sum(X) / n
        s2 = sum((x - m) ** 2 for x in X) / (n - 1)
        th, b, _ = ref["jackknife"](xs, "plugin_variance")
        if not math.isclose(th - b, float(s2), rel_tol=1e-9, abs_tol=1e-12):
            fails.append(f"corrected plug-in variance {th - b} is not s^2 = {float(s2)} (n={n})")
        se = ref["jackknife"](xs, "mean")[2]
        if not math.isclose(se, math.sqrt(s2 / n), rel_tol=1e-9, abs_tol=1e-12):
            fails.append(f"jackknife se of the mean {se} is not s / sqrt(n) = {math.sqrt(s2 / n)} (n={n})")
        if n % 2 == 0:
            srt = sorted(xs)
            gap = srt[n // 2] - srt[n // 2 - 1]
            se = ref["jackknife"](xs, "median")[2]
            if not math.isclose(se, gap * math.sqrt(n - 1) / 2, rel_tol=1e-9, abs_tol=1e-12):
                fails.append(f"even n: median se {se} should be gap sqrt(n - 1) / 2 = {gap * math.sqrt(n - 1) / 2}")
    return fails
