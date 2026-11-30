"""Independent oracle for the exact bootstrap.

- n <= 6: brute force over all n^n ordered resamples (itertools.product), every statistic recomputed from the
  resampled list itself, moments in exact rational arithmetic (the float data are exact binary fractions; only a
  standard deviation needs a float square root).
- Larger n: no enumeration at all. Counting formulas for order statistics of n draws from n ranked points
  (equal values ranked by position), in exact integers:
    mean      the exact bootstrap variance of the mean is the plug-in variance over n (and the bias is 0);
    midrange  #(min* = a, max* = b) = (b-a+1)^n - 2(b-a)^n + (b-a-1)^n for a < b, and 1 for a = b;
    median    odd n = 2m + 1: #(median* <= a) = sum_{j > m} C(n, j) a^j (n-a)^(n-j);
              even n = 2m: #(X*_(m) <= a, X*_(m+1) <= b) for a <= b is a trinomial sum over the number of draws
              with rank <= a and with rank in (a, b], then differenced in two dimensions.
  The plug-in sd has no counting formula: a dynamic programme over the data points with power-sum states and
  sequential binomial weights (see _sd_dp).
check() compares the reference's two median methods with each other and with brute force on random samples."""
import itertools
import math
from fractions import Fraction


def distinct_resamples(n):
    # count multisets by brute force for small n, by the recursion M(n, k) = sum_j M(n - j, k - 1) otherwise
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def M(total, parts):            # compositions of `total` into `parts` non-negative parts
        if parts == 1:
            return 1
        return sum(M(total - j, parts - 1) for j in range(total + 1))
    return M(n, n)


def _median(v):
    s = sorted(v)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def _stat(v, stat):
    n = len(v)
    if stat == "mean":
        return sum(v) / n
    if stat == "median":
        return _median(v)
    if stat == "midrange":
        return (min(v) + max(v)) / 2
    if stat == "plugin_sd":
        m = sum(v) / n
        return sum((x - m) ** 2 for x in v) / n        # squared; rooted by the caller
    raise ValueError(stat)


def _brute(xs, stat):
    X = [Fraction(x) for x in xs]
    n = len(X)
    vals = []
    for idx in itertools.product(range(n), repeat=n):
        vals.append(_stat([X[i] for i in idx], stat))
    t0 = _stat(X, stat)
    if stat == "plugin_sd":
        roots = [math.sqrt(v) for v in vals]
        mean = math.fsum(roots) / len(roots)
        var = math.fsum((r - mean) ** 2 for r in roots) / len(roots)
        return [mean - math.sqrt(t0), math.sqrt(var)]
    N = len(vals)
    mean = sum(vals) / N
    var = sum((v - mean) ** 2 for v in vals) / N
    return [float(mean - t0), math.sqrt(var)]


def _moments(pmf, xs_sorted, t0):
    tot = sum(pmf.values())
    mean = sum(c * v for v, c in pmf.items()) / tot
    var = sum(c * (v - mean) ** 2 for v, c in pmf.items()) / tot
    return [float(mean - t0), math.sqrt(var)]


def _counting(xs, stat):
    s = sorted(Fraction(x) for x in xs)
    n = len(s)
    if stat == "mean":
        m = sum(s) / n
        return [0.0, math.sqrt(sum((x - m) ** 2 for x in s) / n / n)]
    pmf = {}
    if stat == "midrange":
        for a in range(1, n + 1):
            for b in range(a, n + 1):
                d = b - a
                cnt = 1 if d == 0 else (d + 1) ** n - 2 * d ** n + (d - 1) ** n
                v = (s[a - 1] + s[b - 1]) / 2
                pmf[v] = pmf.get(v, 0) + cnt
        return _moments(pmf, s, (s[0] + s[-1]) / 2)
    if stat == "median":
        if n % 2:
            m = n // 2
            cum = [sum(math.comb(n, j) * a ** j * (n - a) ** (n - j) for j in range(m + 1, n + 1)) for a in range(n + 1)]
            for a in range(1, n + 1):
                pmf[s[a - 1]] = pmf.get(s[a - 1], 0) + cum[a] - cum[a - 1]
            return _moments(pmf, s, s[m])
        m = n // 2

        def F(a, b):                # #(X*_(m) <= a and X*_(m+1) <= b), ranks, a <= b
            tot = 0
            for i in range(m, n + 1):                   # draws with rank <= a
                for j in range(max(0, m + 1 - i), n - i + 1):   # draws with rank in (a, b]
                    tot += math.comb(n, i) * math.comb(n - i, j) * a ** i * (b - a) ** j * (n - b) ** (n - i - j)
            return tot

        def G(a, b):                # any a, b: when a > b the first condition is implied by the second
            return F(min(a, b), b)

        for a in range(1, n + 1):
            for b in range(a, n + 1):
                cnt = G(a, b) - G(a - 1, b) - G(a, b - 1) + G(a - 1, b - 1)
                if cnt:
                    v = (s[a - 1] + s[b - 1]) / 2
                    pmf[v] = pmf.get(v, 0) + cnt
        return _moments(pmf, s, (s[m - 1] + s[m]) / 2)
    raise ValueError(stat)


def _sd_dp(xs):
    """Plug-in sd for n > 6: a dynamic programme over the data points. The state after deciding how often each of
    the first j points is drawn is (draws so far, sum of drawn values, sum of their squares), with an exact integer
    count of ordered resamples, extended by C(draws left, c) for c draws of the next point. Equal states merge. The
    sd is then sqrt(Q/n - (S/n)^2) in exact rationals before the root, a different route from the reference's
    count-weighted deviations."""
    X = [Fraction(x) for x in xs]
    n = len(X)
    states = {(0, Fraction(0), Fraction(0)): 1}
    for x in X:
        nxt = {}
        for (used, S, Q), cnt in states.items():
            for c in range(n - used + 1):
                key = (used + c, S + c * x, Q + c * x * x)
                nxt[key] = nxt.get(key, 0) + cnt * math.comb(n - used, c)
        states = nxt
    vals = [(cnt, math.sqrt(Q / n - (S / n) ** 2)) for (used, S, Q), cnt in states.items() if used == n]
    total = n ** n
    assert sum(c for c, _ in vals) == total
    mean = math.fsum(c * v for c, v in vals) / total
    var = math.fsum(c * (v - mean) ** 2 for c, v in vals) / total
    m = sum(X) / n
    return [mean - math.sqrt(sum((x - m) ** 2 for x in X) / n), math.sqrt(var)]


def exact_bootstrap(xs, stat):
    if len(xs) <= 6:
        return _brute(xs, stat)
    if stat == "plugin_sd":
        return _sd_dp(xs)
    return _counting(xs, stat)


def bootstrap_median(xs):
    if len(xs) % 2 == 0:
        return None
    return _decimal_median(xs)


def _decimal_median(xs):
    """Odd n: P(median* <= x_(k)) = P(Bin(n, k/n) >= m + 1), each tail from the pmf recursion in 40-digit decimal
    arithmetic (exact integers for n <= 9 would also do, but are slow for n in the hundreds)."""
    from decimal import Decimal, localcontext, Context
    n = len(xs)
    m = n // 2
    s = sorted(Fraction(x) for x in xs)
    with localcontext(Context(prec=40, Emin=-10 ** 7, Emax=10 ** 7)):
        cdf = [Decimal(0)]
        for k in range(1, n + 1):
            p = Decimal(k) / n
            q = 1 - p
            if k == n:
                cdf.append(Decimal(1))
                continue
            pmf = q ** n                                   # P(Bin = 0)
            tail = Decimal(0)
            for j in range(n + 1):
                if j >= m + 1:
                    tail += pmf
                pmf = pmf * (n - j) / (j + 1) * p / q
            cdf.append(tail)
        probs = [cdf[k] - cdf[k - 1] for k in range(1, n + 1)]
        ds = [Decimal(v.numerator) / Decimal(v.denominator) for v in s]
        mean = sum(p * v for p, v in zip(probs, ds))
        var = sum(p * (v - mean) ** 2 for p, v in zip(probs, ds))
        return [float(mean - ds[m]), float(var.sqrt())]


def check(ref):
    import random
    rng = random.Random(8)
    fails = []
    for trial in range(12):
        n = rng.choice([3, 5, 7])
        xs = [rng.choice([0.5, 1.0, 1.5, 2.0, 3.25, -1.0]) if trial % 3 == 0 else round(rng.gauss(0, 1), 3) for _ in range(n)]
        a, b = ref["exact_bootstrap"](xs, "median"), ref["bootstrap_median"](xs)
        if not all(math.isclose(u, v, rel_tol=1e-9, abs_tol=1e-12) for u, v in zip(a, b)):
            fails.append(f"exact_bootstrap(median) {a} and bootstrap_median {b} disagree on {xs}")
        for stat in ("median", "midrange", "mean"):
            if n <= 5:
                got, want = ref["exact_bootstrap"](xs, stat), _counting(xs, stat)
                if not all(math.isclose(u, v, rel_tol=1e-9, abs_tol=1e-12) for u, v in zip(got, want)):
                    fails.append(f"{stat} on {xs}: reference {got}, counting formula {want}")
    for n in (4, 6):                 # the even-n median formula against brute force
        xs = [round(rng.gauss(0, 1), 3) for _ in range(n)]
        if not all(math.isclose(u, v, rel_tol=1e-9, abs_tol=1e-12) for u, v in zip(_counting(xs, "median"), _brute(xs, "median"))):
            fails.append(f"oracle self-check: even-n median counting formula disagrees with brute force on {xs}")
    return fails
