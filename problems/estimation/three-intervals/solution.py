"""Three confidence intervals for a binomial proportion, from three asymptotic tests.

Wald: estimate the standard error at p_hat:  p_hat +- z sqrt(p_hat (1 - p_hat) / n). Collapses to a point at k = 0 or n.

Score (Wilson): keep every p that the score test does not reject, |p_hat - p| <= z sqrt(p (1 - p) / n). Squaring gives
the quadratic (1 + z^2/n) p^2 - (2 p_hat + z^2/n) p + p_hat^2 <= 0, whose roots are
    centre = (p_hat + z^2 / (2n)) / (1 + z^2/n),   half = z sqrt(p_hat (1 - p_hat) / n + z^2 / (4 n^2)) / (1 + z^2/n).
centre - half cancels when the lower root is tiny; use the product of the roots instead,
lo hi = p_hat^2 / (1 + z^2/n). The upper end is centre + half when p_hat <= 1/2 (a sum of positive terms) and the
mirror image 1 - lo(n - k) otherwise.

Likelihood ratio: keep every p with D(p) = 2 [l(p_hat) - l(p)] <= z^2, l(p) = k log p + (n - k) log(1 - p).
D is convex with minimum 0 at p_hat. Each root is found by bisection on p over the floats, until no float lies
between the bracket ends, so a root of 1e-18 keeps its relative precision. log p and log1p(-p) are both exact for a
float p, while recovering log p from log(1 - p) (or p as 1 - (1 - p)) would lose a tiny root's digits.
At k = 0 the lower end is 0 and the upper one is 1 - exp(-z^2 / (2n)) = -expm1(-z^2 / (2n)).

Time O(1) for Wald and score; O(precision) bisection steps for the likelihood interval.
"""
import math


def wald_interval(k, n, z):
    p = k / n
    h = z * math.sqrt(p * (1 - p) / n)
    return [p - h, p + h]


def _wilson_upper_direct(k, n, z):
    """centre + half: a sum of positive terms, accurate however small it is."""
    p, z2 = k / n, z * z / n
    return (p + z2 / 2 + z * math.sqrt(p * (1 - p) / n + z2 / (4 * n))) / (1 + z2)


def _wilson_lower(k, n, z):
    if k == 0:
        return 0.0
    p, z2 = k / n, z * z / n
    return p * p / ((1 + z2) * _wilson_upper_direct(k, n, z))


def score_interval(k, n, z):
    lo = _wilson_lower(k, n, z)
    # the upper end directly when it is small; as 1 - (mirrored lower end) when it is near 1
    hi = _wilson_upper_direct(k, n, z) if 2 * k <= n else 1.0 - _wilson_lower(n - k, n, z)
    return [lo, min(hi, 1.0)]


def _dev(k, n, p):
    """2 [l(p_hat) - l(p)]: log p and log(1 - p) are both accurate for a float p in (0, 1)."""
    out = 0.0
    if k:
        out += k * (math.log(k / n) - math.log(p))
    if n - k:
        out += (n - k) * (math.log1p(-k / n) - math.log1p(-p))
    return 2 * out


def _bisect(inside, a, b):
    """a is inside the interval, b outside: halve until the floats between them run out."""
    for _ in range(5000):
        m = 0.5 * (a + b)
        if m in (a, b):
            break
        if inside(m):
            a = m
        else:
            b = m
    return a


def lr_interval(k, n, z):
    z2 = z * z
    p = k / n
    inside = lambda q: _dev(k, n, q) <= z2
    if k == 0:
        lo = 0.0
    elif k == n:
        lo = math.exp(-z2 / (2 * n))           # n log p = -z^2 / 2
    else:
        lo = _bisect(inside, p, 0.0)
    if k == 0:
        hi = -math.expm1(-z2 / (2 * n))
    elif k == n:
        hi = 1.0
    else:
        hi = _bisect(inside, p, 1.0)
    return [lo, hi]
