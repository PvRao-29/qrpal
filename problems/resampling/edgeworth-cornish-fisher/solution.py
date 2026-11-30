"""Edgeworth and Cornish-Fisher expansions for a standardised mean, and the exact answer for gamma data.

S_n = sqrt(n)(x_bar - mu)/sigma has cumulants 0, 1, g/sqrt(n), k/n, ... (g = skewness, k = excess kurtosis), so
its characteristic function is exp(-t^2/2) exp(g (it)^3 / (6 sqrt n) + k (it)^4 / (24 n) + ...). Expand the second
factor to order 1/n:  1 + g (it)^3/(6 sqrt n) + [k (it)^4/24 + g^2 (it)^6/72] / n.
(it)^r exp(-t^2/2) is the transform of He_r(x) phi(x) (He the probabilists' Hermite polynomials), and
int_{-inf}^x He_r phi = -He_{r-1}(x) phi(x). Hence
    P(S_n <= x) ~ Phi(x) - phi(x) [ g He_2(x) / (6 sqrt n) + ( k He_3(x)/24 + g^2 He_5(x)/72 ) / n ],
He_2 = x^2 - 1, He_3 = x^3 - 3x, He_5 = x^5 - 10x^3 + 15x.

Cornish-Fisher: write F(x) = Phi(x) - phi(x)[e A(x) + e^2 B(x)], e = 1/sqrt n, and look for q = z + e a1 + e^2 a2 with
F(q) = Phi(z). Taylor expansion gives a1 = A(z), a2 = B(z) + A(z)A'(z) - z A(z)^2 / 2, i.e.
    q = z + g (z^2 - 1)/(6 sqrt n) + [ k (z^3 - 3z)/24 - g^2 (2z^3 - 5z)/36 ] / n.

Exact for gamma(shape a) data: the sum of n draws is Gamma(n a), so P(S_n <= x) = P(n a, n a + x sqrt(n a)), the
regularised lower incomplete gamma function, by its power series below the mean and the Lentz continued fraction
for the upper tail above it.

Time O(1) for the expansions; O(sqrt(n a)) terms for the incomplete gamma. Space O(1).
"""
import math


def _phi(x):
    return math.exp(-x * x / 2) / math.sqrt(2 * math.pi)


def _Phi(x):
    return 0.5 * math.erfc(-x / math.sqrt(2))


def edgeworth_cdf(x, n, skew, exkurt, terms):
    out = _Phi(x)
    if terms >= 1:
        out -= _phi(x) * skew * (x * x - 1) / (6 * math.sqrt(n))
    if terms >= 2:
        out -= _phi(x) * (exkurt * (x ** 3 - 3 * x) / 24 + skew ** 2 * (x ** 5 - 10 * x ** 3 + 15 * x) / 72) / n
    return out


def _Phi_inv(p):
    lo, hi, x = -40.0, 40.0, 0.0
    for _ in range(200):
        f = _Phi(x) - p
        if f > 0:
            hi = x
        else:
            lo = x
        d = _phi(x)
        nx = x - f / d if d > 0 else (lo + hi) / 2
        if not (lo < nx < hi):
            nx = (lo + hi) / 2
        if nx == x:
            break
        x = nx
    return x


def cornish_fisher_quantile(p, n, skew, exkurt, terms):
    z = _Phi_inv(p)
    q = z
    if terms >= 1:
        q += skew * (z * z - 1) / (6 * math.sqrt(n))
    if terms >= 2:
        q += (exkurt * (z ** 3 - 3 * z) / 24 - skew ** 2 * (2 * z ** 3 - 5 * z) / 36) / n
    return q


def _gamma_p(a, y):
    """Regularised lower incomplete gamma P(a, y), y > 0."""
    log_pref = a * math.log(y) - y - math.lgamma(a)
    if y < a + 1:
        term = 1.0 / a
        tot = term
        k = 0
        while True:
            k += 1
            term *= y / (a + k)
            tot += term
            if term < tot * 1e-17:
                break
        return math.exp(log_pref) * tot
    # Q(a, y) by the continued fraction (modified Lentz)
    tiny = 1e-300
    b = y + 1 - a
    c = 1 / tiny
    d = 1 / b
    h = d
    i = 0
    while True:
        i += 1
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = tiny if abs(d) < tiny else d
        c = b + an / c
        c = tiny if abs(c) < tiny else c
        d = 1 / d
        delta = d * c
        h *= delta
        if abs(delta - 1) < 1e-16:
            break
    return 1 - math.exp(log_pref) * h


def gamma_mean_cdf(x, n, shape):
    a = n * shape
    y = a + x * math.sqrt(a)
    if y <= 0:
        return 0.0
    return _gamma_p(a, y)
