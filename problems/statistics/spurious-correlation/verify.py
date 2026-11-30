"""Independent oracle for Spurious Correlation, at 40 significant digits.

- min_significant_corr: bisection for the smallest r with atanh(r) sqrt(n - 3) >= z, atanh written as
  (1/2) ln((1 + r) / (1 - r));
- sample_size_for_corr: search (doubling, then bisection over integers) for the smallest n >= 4 meeting the same
  condition, with r and z read as the decimals they are written as;
- corr_t_stat: no formula in r. Build a data set whose sample correlation is exactly r (orthonormal centred
  vectors u, v from Gram-Schmidt on k and k^2; x = u, y = r u + sqrt(1 - r^2) v), run OLS with an intercept,
  and compute the slope over its standard error from the residuals, as the statement defines it.
"""
from decimal import Decimal as D, localcontext


def _sig(r, n, z):
    r, z = D(r), D(z)
    return ((1 + r) / (1 - r)).ln() / 2 * D(n - 3).sqrt() >= z


def min_significant_corr(n, z):
    with localcontext() as c:
        c.prec = 40
        lo, hi = D(0), D(1)
        for _ in range(200):
            mid = (lo + hi) / 2
            if mid < 1 and _sig(mid, n, repr(z)):
                hi = mid
            else:
                lo = mid
        return float(hi)


def sample_size_for_corr(r, z):
    with localcontext() as c:
        c.prec = 40
        r, z = abs(D(repr(r))), D(repr(z))
        ok = lambda n: _sig(r, n, z)
        hi = 4
        while not ok(hi):
            hi *= 2
        lo = max(3, hi // 2)          # ok(lo) is false unless lo == 3 (never tested)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if ok(mid):
                hi = mid
            else:
                lo = mid
        return max(4, hi)


def corr_t_stat(r, n):
    with localcontext() as c:
        c.prec = 40
        ones = [D(1)] * n
        def ortho(v, basis):
            for b in basis:
                v = [a - sum(x * y for x, y in zip(v, b)) / sum(y * y for y in b) * bb for a, bb in zip(v, b)]
            norm = sum(a * a for a in v).sqrt()
            return [a / norm for a in v]
        u = ortho([D(k) for k in range(n)], [ones])
        v = ortho([D(k * k) for k in range(n)], [ones, u])
        r = D(repr(r))
        x, y = u, [r * a + (1 - r * r).sqrt() * b for a, b in zip(u, v)]
        mx, my = sum(x) / n, sum(y) / n
        sxx = sum((a - mx) ** 2 for a in x)
        b = sum((a - mx) * (bb - my) for a, bb in zip(x, y)) / sxx
        a0 = my - b * mx
        s2 = sum((bb - a0 - b * a) ** 2 for a, bb in zip(x, y)) / (n - 2)
        return float(b / (s2 / sxx).sqrt())
