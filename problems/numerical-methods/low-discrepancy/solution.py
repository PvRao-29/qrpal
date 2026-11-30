"""Van der Corput and Halton sequences, star discrepancy, and the correlation problem of large bases.

Radical inverse: write n = sum d_k b^k in base b and mirror the digits about the radix point:
phi_b(n) = sum d_k b^{-k-1}. Accumulate the mirrored digits as an integer numerator over b^K and divide once, so
the result is the correctly rounded value of the exact rational.

Halton: point i (i = 1, 2, ...) is (phi_2(i), phi_3(i), phi_5(i), ...), one prime base per coordinate. Distinct
primes keep the coordinates from repeating each other's patterns.

Star discrepancy in one dimension: D* = sup_t |#{x_i < t}/N - t|. Between sorted points the count is constant and
the error is linear in t, so the supremum is approached at the points: just before x_(i) the count is i - 1
(error x_(i) - (i-1)/N), just after it is i (error i/N - x_(i)). So D* = max_i max(x_(i) - (i-1)/N, i/N - x_(i))
(= 1/(2N) + max_i |x_(i) - (2i - 1)/(2N)|).

Correlation: plain Pearson correlation of two coordinates over the first n points.

Time O(log_b n) per radical inverse, O(N log N) for the discrepancy.
"""
import math


def van_der_corput(n: int, base: int) -> float:
    num, den = 0, 1
    while n > 0:
        n, d = divmod(n, base)
        num = num * base + d
        den *= base
    return num / den


def _primes(k):
    out, c = [], 2
    while len(out) < k:
        if all(c % p for p in out if p * p <= c):
            out.append(c)
        c += 1
    return out


def halton(n: int, dims: int) -> list:
    bases = _primes(dims)
    return [[van_der_corput(i, b) for b in bases] for i in range(1, n + 1)]


def star_discrepancy(xs: list) -> float:
    s = sorted(xs)
    N = len(s)
    return max(max(x - i / N, (i + 1) / N - x) for i, x in enumerate(s))


def halton_correlation(n: int, d1: int, d2: int) -> float:
    b = _primes(max(d1, d2) + 1)
    u = [van_der_corput(i, b[d1]) for i in range(1, n + 1)]
    v = [van_der_corput(i, b[d2]) for i in range(1, n + 1)]
    mu, mv = sum(u) / n, sum(v) / n
    suv = sum((x - mu) * (y - mv) for x, y in zip(u, v))
    suu = sum((x - mu) ** 2 for x in u)
    svv = sum((y - mv) ** 2 for y in v)
    return suv / math.sqrt(suu * svv)
