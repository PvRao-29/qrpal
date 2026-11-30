"""Independent oracle for low-discrepancy.

- van_der_corput: the recursion phi_b(n) = (n mod b + phi_b(n // b)) / b in exact fractions;
- halton: coordinates from that recursion, bases from a sieve of Eratosthenes;
- star_discrepancy: brute force over every candidate t, in exact fractions: t = 0, t = 1, each point, and just to
  the right of each point (count of x_i <= t), taking |count/N - t| for each;
- halton_correlation: exact means and sums of squares in fractions, the square root in 50-digit decimals.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Fr


def _phi(n, b):
    return Fr(0) if n == 0 else (n % b + _phi(n // b, b)) / Fr(b)


def van_der_corput(n, base):
    return float(_phi(n, base))


def _sieve(k):
    limit = 30
    while True:
        is_p = [True] * (limit + 1)
        is_p[0] = is_p[1] = False
        for i in range(2, int(limit ** 0.5) + 1):
            if is_p[i]:
                for j in range(i * i, limit + 1, i):
                    is_p[j] = False
        ps = [i for i, v in enumerate(is_p) if v]
        if len(ps) >= k:
            return ps[:k]
        limit *= 2


def halton(n, dims):
    bs = _sieve(dims)
    return [[float(_phi(i, b)) for b in bs] for i in range(1, n + 1)]


def star_discrepancy(xs):
    X = [Fr(x) for x in xs]
    N = len(X)
    best = Fr(0)
    for t in X + [Fr(0), Fr(1)]:
        below = sum(1 for x in X if x < t)
        upto = sum(1 for x in X if x <= t)
        best = max(best, abs(Fr(below, N) - t))
        if t < 1:
            best = max(best, abs(Fr(upto, N) - t))      # the limit as t' decreases to t from the right
    return float(best)


def halton_correlation(n, d1, d2):
    bs = _sieve(max(d1, d2) + 1)
    u = [_phi(i, bs[d1]) for i in range(1, n + 1)]
    v = [_phi(i, bs[d2]) for i in range(1, n + 1)]
    mu, mv = sum(u) / n, sum(v) / n
    suv = sum((x - mu) * (y - mv) for x, y in zip(u, v))
    suu = sum((x - mu) ** 2 for x in u)
    svv = sum((y - mv) ** 2 for y in v)
    with localcontext() as c:
        c.prec = 50
        q = suu * svv
        return float(D(suv.numerator) / D(suv.denominator) / (D(q.numerator) / D(q.denominator)).sqrt())


def check(ref):
    """The first b^k points of the van der Corput sequence (n = 0 .. b^k - 1) are exactly the grid j / b^k."""
    fails = []
    for b, k in ((2, 10), (3, 6), (5, 4), (7, 3)):
        pts = sorted(ref["van_der_corput"](n, b) for n in range(b ** k))
        if pts != [j / b ** k for j in range(b ** k)]:
            fails.append(f"the first {b}^{k} points in base {b} are not the grid j / {b}^{k}")
    return fails
