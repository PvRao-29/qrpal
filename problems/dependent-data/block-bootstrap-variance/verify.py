"""Independent oracle for the block bootstrap moments. Exact fractions throughout.

- Small cases (N^k <= 40000 start tuples): enumerate every equally likely choice of block starts, build the
  resampled series literally (concatenate, truncate to n), and take the mean and variance of its average.
- Otherwise: position by position. Resampled value t sits at position p = t mod b of block l = t // b. Two values
  in the same block are read from the same start, E[x*_s x*_t] = mean_i x_{i+p} x_{i+q}; values in different blocks
  are independent, E[x*_s x*_t] = mean_i x_{i+p} * mean_i x_{i+q}. Sum E[x*_s x*_t] over all pairs and subtract the
  squared mean (exact, so the cancellation is harmless).
Neither route uses the block-sum decomposition of solution.py. Inputs with n^2 + b^2 n above 4e5 are skipped.
check(): b = 1 is the i.i.d. bootstrap, b = n has variance 0, and with b dividing n the circular variance equals
the Bartlett kernel sum of circular autocovariances, (1/n) sum_{|j|<b} (1 - |j|/b) c_j."""
import itertools
import math
from fractions import Fraction


def _setup(xs, b, circular):
    n = len(xs)
    X = [Fraction(x) for x in xs]
    N = n if circular else n - b + 1
    k = -(-n // b)
    get = (lambda i: X[i % n]) if circular else (lambda i: X[i])
    return n, X, N, k, get


def _enumerate(xs, b, circular):
    n, X, N, k, get = _setup(xs, b, circular)
    vals = []
    for starts in itertools.product(range(N), repeat=k):
        series = [get(s + p) for s in starts for p in range(b)][:n]
        vals.append(sum(series) / n)
    m = sum(vals) / len(vals)
    return m, sum((v - m) ** 2 for v in vals) / len(vals)


def _positions(xs, b, circular):
    n, X, N, k, get = _setup(xs, b, circular)
    mean_p = [sum(get(i + p) for i in range(N)) / N for p in range(b)]
    pair = {}
    total = Fraction(0)
    for s in range(n):
        for t in range(n):
            ps, pt = s % b, t % b
            if s // b == t // b:
                key = (ps, pt)
                if key not in pair:
                    pair[key] = sum(get(i + ps) * get(i + pt) for i in range(N)) / N
                total += pair[key]
            else:
                total += mean_p[ps] * mean_p[pt]
    m = sum(mean_p[t % b] for t in range(n)) / n
    return m, total / (n * n) - m * m


def _moments(xs, b, circular):
    n = len(xs)
    if b < 1 or b > n:
        return None
    N = n if circular else n - b + 1
    k = -(-n // b)
    if N ** k <= 40000:
        return _enumerate(xs, b, circular)
    return _positions(xs, b, circular)


def covers(t):
    xs, b = t["args"][0], t["args"][1]
    n = len(xs)
    return b > n or n * n + b * b * n <= 4e5


def mbb_mean(xs, b):
    m = _moments(xs, b, False)
    return None if m is None else float(m[0])


def mbb_variance(xs, b):
    m = _moments(xs, b, False)
    return None if m is None else float(m[1])


def cbb_variance(xs, b):
    m = _moments(xs, b, True)
    return None if m is None else float(m[1])


def check(ref):
    import random
    rng = random.Random(9)
    fails = []
    for _ in range(25):
        n = rng.randint(2, 60)
        xs = [round(rng.gauss(0, 1), 3) for _ in range(n)]
        m = sum(xs) / n
        pv = sum((x - m) ** 2 for x in xs) / n
        if not math.isclose(ref["mbb_variance"](xs, 1), pv / n, rel_tol=1e-9, abs_tol=1e-15):
            fails.append("b = 1 should be the i.i.d. bootstrap, variance s_n^2 / n")
        if abs(ref["mbb_variance"](xs, n)) > 1e-15 or not math.isclose(ref["mbb_mean"](xs, n), m, rel_tol=1e-12, abs_tol=1e-15):
            fails.append("b = n: one block, the original series")
        divisors = [b for b in range(1, n + 1) if n % b == 0]
        b = rng.choice(divisors)
        d = [x - m for x in xs]
        c = [sum(d[t] * d[(t + j) % n] for t in range(n)) / n for j in range(b)]
        bart = (c[0] + 2 * sum((1 - j / b) * c[j] for j in range(1, b))) / n
        if not math.isclose(ref["cbb_variance"](xs, b), bart, rel_tol=1e-9, abs_tol=1e-15):
            fails.append(f"circular variance with b = {b} | n = {n} should equal the Bartlett sum")
    return fails
