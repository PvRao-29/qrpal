"""Likelihood ratio tests with Wilks' chi-squared calibration.

Wilks: for nested models, 2 (max log L over the big model - max log L over the null) is approximately chi-squared
with degrees of freedom = the number of free parameters the null removes.

Poisson rates: c_i ~ Poisson(lambda_i t_i). Unrestricted MLE lambda_i = c_i / t_i; under H0 one rate,
lambda = C / T with C = sum c, T = sum t. With e_i = t_i C / T (expected counts under H0),
    2 log LR = 2 sum [c_i log(c_i / e_i) - (c_i - e_i)],   df = k - 1,
(the second part sums to zero but keeps every term >= 0). Each term is computed as e h(u) with u = (c - e) / e and
h(u) = (1 + u) log(1 + u) - u, by its Taylor series when |u| is small, so that huge counts with small relative
differences lose nothing to cancellation.

Independence in an r x c table: E_ij = R_i C_j / N, G = 2 sum O log(O / E), df = (r - 1)(c - 1). Same term-wise form.

chi2_sf: Q(df / 2, x / 2), the regularised upper incomplete gamma function, from its power series (for x / 2 < a + 1,
as 1 - P) or Lentz's continued fraction (otherwise), with the prefactor exp(-y + a log y - lgamma(a)) taken in log
space so that p-values near 1e-300 survive.

Time O(cells) plus O(df + iterations) for the tail.
"""
import math


def _h(u):
    """(1 + u) log(1 + u) - u, accurate for small u."""
    if u == 0:
        return 0.0
    if abs(u) < 1e-3:
        # u^2/2 - u^3/6 + u^4/12 - u^5/20 + ...: sum_k (-1)^k u^k / (k (k - 1)), k >= 2
        s, term, k = 0.0, u * u, 2
        while True:
            add = term / (k * (k - 1)) * (1 if k % 2 == 0 else -1)
            s += add
            if abs(add) <= 1e-18 * abs(s):
                return s
            term *= u
            k += 1
    if u == -1:
        return 1.0
    return (1 + u) * math.log1p(u) - u


def _g_terms(obs, exp_):
    return 2 * math.fsum(e * _h((o - e) / e) for o, e in zip(obs, exp_) if e > 0)


def chi2_sf(x, df):
    if x <= 0:
        return 1.0
    a, y = df / 2, x / 2
    if y < a + 1:
        # P(a, y) by the series  e^-y y^a / Gamma(a + 1) * sum_n y^n / ((a + 1) ... (a + n))
        term = total = 1.0
        n = 0
        while abs(term) > 1e-17 * total:
            n += 1
            term *= y / (a + n)
            total += term
        p = math.exp(-y + a * math.log(y) - math.lgamma(a + 1)) * total
        return max(0.0, 1.0 - p)
    # continued fraction for Q(a, y), modified Lentz
    tiny = 1e-300
    b = y + 1 - a
    c = 1 / tiny
    d = 1 / b
    f = d
    i = 1
    while True:
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = tiny if abs(d) < tiny else d
        c = b + an / c
        c = tiny if abs(c) < tiny else c
        d = 1 / d
        delta = d * c
        f *= delta
        if abs(delta - 1) < 1e-16:
            break
        i += 1
    return math.exp(-y + a * math.log(y) - math.lgamma(a)) * f


def poisson_rate_lrt(counts, exposures):
    C, T = sum(counts), math.fsum(exposures)
    df = len(counts) - 1
    if C == 0:
        return [0.0, df, 1.0]
    e = [t * C / T for t in exposures]
    g = _g_terms(counts, e)
    return [g, df, chi2_sf(g, df)]


def independence_lrt(table):
    rows = [sum(r) for r in table]
    cols = [sum(c) for c in zip(*table)]
    n = sum(rows)
    obs, exp_ = [], []
    for i, r in enumerate(table):
        for j, o in enumerate(r):
            obs.append(o)
            exp_.append(rows[i] * cols[j] / n)
    df = (len(rows) - 1) * (len(cols) - 1)
    g = _g_terms(obs, exp_)
    return [g, df, chi2_sf(g, df)]
