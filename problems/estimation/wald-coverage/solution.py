"""Exact coverage of the Wald interval for a binomial proportion, and its worst case over p.

Coverage at p: C(p) = sum over k of P(X = k) 1{p in [k/n - z se_k, k/n + z se_k]}, se_k = sqrt(k (n - k)) / n^1.5.
Squaring, p is covered by outcome k iff (k - n p)^2 <= z^2 k (n - k) / n, i.e.
    k^2 (1 + z^2/n) - k (2 n p + z^2) + n^2 p^2 <= 0,
a quadratic in k with positive leading coefficient: the covering outcomes form the run of integers between its roots
    k = (2 n p + z^2 -+ z sqrt(z^2 + 4 n p (1 - p))) / (2 (1 + z^2/n)).
So C(p) = P(k1 <= X <= k2), a sum over O(z sqrt(n p (1 - p))) terms, each pmf evaluated in log space by Loader's
saddle-point formula (stirlerr and bd0), which stays accurate at n = 10^5 where lgamma differences do not.

Worst case. As p moves, the run [k1, k2] changes only when p crosses an endpoint L_k or U_k of some interval.
Between two consecutive endpoints the run is fixed, say {a..b}, and P_p(a <= X <= b) is unimodal in p (its
derivative n [pmf_{n-1}(a - 1) - pmf_{n-1}(b)] changes sign once, from + to -), so on each piece its infimum is at
one end of the piece, as a one-sided limit. The infimum over [p_lo, p_hi] is the smallest of these 2 x (#pieces)
values. The jumps make the infimum a limit that is not attained.

Score interval: p covered by k iff (k - n p)^2 <= z^2 n p (1 - p): k in [n p - z sqrt(n p (1 - p)), n p + z sqrt(...)].

Time O(z sqrt(n)) per coverage; O(n^1.5) for the worst case. Space O(n).
"""
import math


_LOG_SQRT_2PI = 0.5 * math.log(2 * math.pi)


def _stirlerr(n):
    """log(n!) - log(sqrt(2 pi n) (n / e)^n), for integers n >= 1 (Loader's error term)."""
    if n <= 15:
        return math.lgamma(n + 1) - (n + 0.5) * math.log(n) + n - _LOG_SQRT_2PI
    nn = n * n
    s0, s1, s2, s3, s4 = 1 / 12, 1 / 360, 1 / 1260, 1 / 1680, 1 / 1188
    if n > 500:
        return (s0 - s1 / nn) / n
    if n > 80:
        return (s0 - (s1 - s2 / nn) / nn) / n
    if n > 35:
        return (s0 - (s1 - (s2 - s3 / nn) / nn) / nn) / n
    return (s0 - (s1 - (s2 - (s3 - s4 / nn) / nn) / nn) / nn) / n


def _bd0(x, m):
    """x log(x / m) + m - x, without cancellation when x is close to m."""
    if abs(x - m) < 0.1 * (x + m):
        v = (x - m) / (x + m)
        s = (x - m) * v
        ej = 2 * x * v
        v2 = v * v
        j = 1
        while True:
            ej *= v2
            s1 = s + ej / (2 * j + 1)
            if s1 == s:
                return s1
            s = s1
            j += 1
    return x * math.log(x / m) + m - x


def _log_pmf(n, k, p):
    """log P(X = k), X ~ Binomial(n, p), by Loader's saddle-point form: accurate to rounding for any n, unlike a
    difference of lgamma values near 10^6."""
    q = 1.0 - p
    if k == 0:
        return n * math.log1p(-p)
    if k == n:
        return n * math.log(p)
    lc = _stirlerr(n) - _stirlerr(k) - _stirlerr(n - k) - _bd0(k, n * p) - _bd0(n - k, n * q)
    return lc - 0.5 * (2 * _LOG_SQRT_2PI + math.log(k) + math.log1p(-k / n))


def _range_prob(n, p, a, b):
    """P(a <= X <= b) for X ~ Binomial(n, p), 0 < p < 1."""
    a, b = max(a, 0), min(b, n)
    if a > b:
        return 0.0
    logs = [_log_pmf(n, k, p) for k in range(a, b + 1)]
    m = max(logs)
    return math.exp(m) * math.fsum(math.exp(x - m) for x in logs)


def _wald_run(n, p, z):
    """[k1, k2]: the outcomes whose Wald interval contains p."""
    c = 1 + z * z / n
    s = z * math.sqrt(z * z + 4 * n * p * (1 - p))
    r1, r2 = (2 * n * p + z * z - s) / (2 * c), (2 * n * p + z * z + s) / (2 * c)
    lo, hi = math.ceil(r1), math.floor(r2)
    covers = lambda k: (k - n * p) ** 2 <= z * z * k * (n - k) / n
    # the roots are only computed to rounding: settle the integers next to them by the direct test
    while lo > 0 and covers(lo - 1):
        lo -= 1
    while lo <= hi and not covers(lo):
        lo += 1
    while hi < n and covers(hi + 1):
        hi += 1
    while hi >= lo and not covers(hi):
        hi -= 1
    return lo, hi


def wald_coverage(n, p, z):
    lo, hi = _wald_run(n, p, z)
    return _range_prob(n, p, lo, hi)


def worst_wald_coverage(n, z, p_lo, p_hi):
    pts = {p_lo, p_hi}
    for k in range(1, n):
        h = z * math.sqrt(k * (n - k)) / n ** 1.5
        for e in (k / n - h, k / n + h):
            if p_lo < e < p_hi:
                pts.add(e)
    pts = sorted(pts)
    best = math.inf
    for a, b in zip(pts, pts[1:]):
        if b <= a:
            continue
        k1, k2 = _wald_run(n, 0.5 * (a + b), z)
        best = min(best, _range_prob(n, a, k1, k2), _range_prob(n, b, k1, k2))
    return best


def score_coverage(n, p, z):
    s = z * math.sqrt(n * p * (1 - p))
    return _range_prob(n, p, math.ceil(n * p - s), math.floor(n * p + s))
