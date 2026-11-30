"""Independent oracle for the stationary bootstrap.

sb_variance never uses the covariance formula of solution.py:
- n <= 6: enumerate every index path (I_0, ..., I_{n-1}) of the resampling chain with its exact probability
  (1/n) prod_t [p/n + q 1(I_t = I_{t-1} + 1 mod n)], and take the variance of the resampled mean directly.
- 6 < n <= 40: E*[X*_s X*_t] = (1/n) x' P^|t-s| x with the full n x n transition matrix P = q Shift + (p/n) 11',
  applied to the raw (not demeaned) data in exact fractions; Var = (1/n^2) sum_{s,t} E*[X*_s X*_t] - xbar^2.
- larger n: the same Markov-chain propagation in floats, v_j = P v_{j-1} computed as q shift(v) + p mean(v).
sb_capture_ratio sums the two autocovariance series term by term in 50-digit decimals; sb_mean_block_for finds q
by bisection on the capture ratio (it is increasing in q for phi > 0) instead of inverting it.
check(): p = 1 is the i.i.d. bootstrap; the variance is monotone in p for a positively autocorrelated series."""
import itertools
import math
from decimal import Decimal, localcontext
from fractions import Fraction


def _enumerate(xs, p):
    n = len(xs)
    X = [Fraction(x) for x in xs]
    P = Fraction(p)
    q = 1 - P
    e1 = e2 = Fraction(0)
    for path in itertools.product(range(n), repeat=n):
        pr = Fraction(1, n)
        for t in range(1, n):
            pr *= P / n + (q if path[t] == (path[t - 1] + 1) % n else 0)
            if pr == 0:
                break
        if pr == 0:
            continue
        m = sum(X[i] for i in path) / n
        e1 += pr * m
        e2 += pr * m * m
    return float(e2 - e1 * e1)


def _chain_exact(xs, p):
    n = len(xs)
    X = [Fraction(x) for x in xs]
    P = Fraction(p)
    q = 1 - P
    M = [[P / n + (q if j == (i + 1) % n else 0) for j in range(n)] for i in range(n)]
    v = X[:]
    total = sum(x * x for x in X) / n * n               # lag 0: n pairs
    for j in range(1, n):
        v = [sum(M[i][k] * v[k] for k in range(n)) for i in range(n)]
        e = sum(X[i] * v[i] for i in range(n)) / n
        total += 2 * (n - j) * e
    xbar = sum(X) / n
    return float(total / (n * n) - xbar * xbar)


def _chain_float(xs, p):
    n = len(xs)
    q = 1 - p
    v = list(xs)
    terms = [math.fsum(x * x for x in xs)]
    for j in range(1, n):
        mv = math.fsum(v) / n
        v = [q * v[(i + 1) % n] + p * mv for i in range(n)]
        terms.append(2 * (n - j) * math.fsum(a * b for a, b in zip(xs, v)) / n)
    xbar = math.fsum(xs) / n
    return math.fsum(terms) / (n * n) - xbar * xbar


def sb_variance(xs, p):
    n = len(xs)
    if n == 0:
        return None
    if n <= 6:
        return _enumerate(xs, p)
    if n <= 40:
        return _chain_exact(xs, p)
    return _chain_float(xs, p)


def _ratio_dec(phi, p):
    with localcontext() as c:
        c.prec = 50
        f, qq = Decimal(phi), 1 - Decimal(p)
        num = den = Decimal(1)
        a, b = Decimal(1), Decimal(1)
        while True:
            a *= qq * f
            b *= f
            num += 2 * a
            den += 2 * b
            if abs(b) < Decimal(10) ** -45:
                break
        return num / den


def sb_capture_ratio(phi, p):
    return float(_ratio_dec(phi, p))


def sb_mean_block_for(phi, ratio):
    if ratio >= 1:
        return None
    with localcontext() as c:
        c.prec = 60
        f, r = Decimal(phi), Decimal(ratio)
        g = lambda q: (1 + q * f) / (1 - q * f) * (1 - f) / (1 + f)
        if g(Decimal(0)) >= r:
            return 1.0
        lo, hi = Decimal(0), Decimal(1)           # bisect on q; g(1) = 1 > ratio
        for _ in range(220):
            mid = (lo + hi) / 2
            if g(mid) < r:
                lo = mid
            else:
                hi = mid
        return float(1 / (1 - (lo + hi) / 2))


def covers(t):
    if t["call"] == "sb_capture_ratio":
        phi, p = t["args"]
        return (1 - p) * phi < 0.9999 and phi < 0.9999
    return True


def check(ref):
    import random
    rng = random.Random(11)
    fails = []
    for _ in range(10):
        n = rng.randint(2, 50)
        xs = [round(rng.gauss(0, 1), 3) for _ in range(n)]
        m = sum(xs) / n
        if not math.isclose(ref["sb_variance"](xs, 1.0), sum((x - m) ** 2 for x in xs) / n / n, rel_tol=1e-9, abs_tol=1e-15):
            fails.append("p = 1 should be the i.i.d. bootstrap")
    x, path = 0.0, []
    for _ in range(80):
        x = 0.8 * x + rng.gauss(0, 1)
        path.append(round(x, 3))
    vals = [ref["sb_variance"](path, p) for p in (1.0, 0.5, 0.2, 0.1)]
    if not all(a < b for a, b in zip(vals, vals[1:])):
        fails.append(f"longer blocks should raise the variance for a persistent series: {vals}")
    return fails
