"""Independent oracle for the Hayashi-Yoshida problem, in exact Fractions.

Small inputs (n m <= 4e6): the definition, a double loop over every pair of intervals with the overlap test
t_{i-1} < s_j and s_{j-1} < t_i. Large inputs: a telescoped form, HY = sum_i da_i (b at the end of the run of J's
overlapping I_i minus b at its start), with the run's ends found by binary search (bisect), so no two-pointer sweep.
Previous-tick prices are found by binary search for every grid point. check() tests on the reference that HY is
symmetric, that HY of a series with itself is its realised variance, and that inserting extra prints at unchanged
prices (a stale quote re-reported) leaves HY unchanged.
"""
import bisect
from decimal import Decimal as D, localcontext
from fractions import Fraction


def _F(v):
    return Fraction(repr(float(v))) if isinstance(v, float) else Fraction(v)


def _hy(ta, pa, tb, pb):
    A, B = [_F(v) for v in pa], [_F(v) for v in pb]
    n, m = len(ta), len(tb)
    total = Fraction(0)
    if n * m <= 4 * 10 ** 6:
        for i in range(1, n):
            for j in range(1, m):
                if ta[i - 1] < tb[j] and tb[j - 1] < ta[i]:
                    total += (A[i] - A[i - 1]) * (B[j] - B[j - 1])
        return total
    for i in range(1, n):
        lo = bisect.bisect_right(tb, ta[i - 1], 1)            # first j >= 1 with s_j > t_{i-1}
        hi = bisect.bisect_left(tb, ta[i], 0) + 1             # last j with s_{j-1} < t_i is (index of first s >= t_i) + 1 - 1
        hi = min(hi, m) - 1
        if lo <= hi:
            total += (A[i] - A[i - 1]) * (B[hi] - B[lo - 1])
    return total


def hy_cov(times_a, prices_a, times_b, prices_b):
    return float(_hy(times_a, prices_a, times_b, prices_b))


def hy_corr(times_a, prices_a, times_b, prices_b):
    A, B = [_F(v) for v in prices_a], [_F(v) for v in prices_b]
    va = sum((y - x) ** 2 for x, y in zip(A, A[1:]))
    vb = sum((y - x) ** 2 for x, y in zip(B, B[1:]))
    if va == 0 or vb == 0:
        return None
    h = _hy(times_a, prices_a, times_b, prices_b)
    with localcontext() as c:
        c.prec = 50
        q = h * h / (va * vb)
        r = (D(q.numerator) / D(q.denominator)).sqrt()
        return float(r if h >= 0 else -r)


def previous_tick_cov(times_a, prices_a, times_b, prices_b, grid):
    pts = []
    for g in grid:
        ia, ib = bisect.bisect_right(times_a, g) - 1, bisect.bisect_right(times_b, g) - 1
        if ia >= 0 and ib >= 0:
            pts.append((_F(prices_a[ia]), _F(prices_b[ib])))
    return float(sum((a2 - a1) * (b2 - b1) for (a1, b1), (a2, b2) in zip(pts, pts[1:])))


def check(ref):
    import random
    rng = random.Random(71)
    fails = []
    for trial in range(30):
        ta = sorted(rng.sample(range(200), rng.randint(1, 40)))
        tb = sorted(rng.sample(range(200), rng.randint(1, 40)))
        pa = [round(rng.gauss(0, 1), 3) for _ in ta]
        pb = [round(rng.gauss(0, 1), 3) for _ in tb]
        h1, h2 = ref["hy_cov"](ta, pa, tb, pb), ref["hy_cov"](tb, pb, ta, pa)
        if abs(h1 - h2) > 1e-12 * max(1, abs(h1)):
            fails.append(f"HY is not symmetric (trial {trial})")
        rv = sum((y - x) ** 2 for x, y in zip(pa, pa[1:]))
        if abs(ref["hy_cov"](ta, pa, ta, pa) - rv) > 1e-12 * max(1, rv):
            fails.append(f"HY of a series with itself is not its realised variance (trial {trial})")
        extra = sorted(set(ta) | set(t + 0.5 for t in rng.sample(ta, len(ta) // 2)))
        ep = [pa[bisect.bisect_right(ta, t) - 1] for t in extra]           # stale re-prints at the last price
        if abs(ref["hy_cov"](extra, ep, tb, pb) - h1) > 1e-12 * max(1, abs(h1)):
            fails.append(f"stale re-prints change HY (trial {trial})")
    return fails
