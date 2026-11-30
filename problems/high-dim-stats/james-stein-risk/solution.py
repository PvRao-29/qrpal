"""Exact risk of the James-Stein estimator and of its positive part, as Poisson mixtures.

Units. x ~ N(theta, sigma^2 I_p). Scaling x and theta by 1/sigma multiplies every loss by 1/sigma^2, so
R(p, ||theta||, sigma) = sigma^2 R(p, ||theta|| / sigma, 1). Below sigma = 1, c = p - 2, lam = ||theta||^2 and
S = ||x||^2 ~ noncentral chi2_p(lam).

James-Stein. Stein's identity gives R_JS = p - c^2 E[1/S]. A noncentral chi-square is a Poisson mixture of
central ones: S | K ~ chi2_{p + 2K}, K ~ Poisson(lam / 2). With E[1 / chi2_nu] = 1 / (nu - 2),

    E[1/S] = sum_k w_k / (p - 2 + 2k),        w_k = e^{-lam/2} (lam/2)^k / k!.

The weights are generated from the Poisson mode outwards by w_{k+1} = w_k (lam/2) / (k + 1) and normalised by
their sum, so nothing underflows when ||theta|| is large (e^{-lam/2} alone would be 0).

Positive part. delta+ = delta_JS on {S >= c} and 0 on {S < c}, so
    R+ = R_JS + E[(lam - L_JS) 1{S < c}],    lam - L_JS = -(1 - c/S)^2 S + 2 (1 - c/S) x'theta.
The identity E[x'theta h(S)] = lam E[h(S')], S' ~ noncentral chi2_{p+2}(lam), turns this into
    R+ = R_JS - A + 2 lam B,
    A = E_p[(S - 2c + c^2/S) 1{S < c}],   B = E_{p+2}[(1 - c/S) 1{S < c}].
For a central chi2_nu with cdf P_nu: E[S 1{S<c}] = nu P_{nu+2}(c), E[1{S<c}] = P_nu(c), E[S^-1 1{S<c}] =
P_{nu-2}(c) / (nu - 2). P_nu(c) is the regularised lower incomplete gamma P(nu/2, c/2), from its power series.
The terms fall super-exponentially in k (P_nu(c) ~ (c/2)^{nu/2} / Gamma(nu/2 + 1)), so the sum stops once
P_{nu-2}(c) is below 1e-300.

Time O(sqrt(lam) + p) for R_JS (terms within ~40 standard deviations of the Poisson mode); the positive part adds
O(K * p) for K series terms, a few hundred at most. Space O(1).
"""
import math


def _inv_mean(p, lam):
    """E[1 / chi2_p(lam)] by the Poisson mixture."""
    mu = lam / 2.0
    if mu == 0:
        return 1.0 / (p - 2)
    mode = int(mu)
    num = den = 0.0
    w = 1.0                                     # unnormalised weight at the mode
    k = mode
    while True:                                 # upwards from the mode
        num += w / (p - 2 + 2 * k)
        den += w
        k += 1
        w *= mu / k
        if w < 1e-18 * den and k > mu:
            break
    w, k = 1.0, mode
    while k > 0:                                # downwards from the mode
        w *= k / mu
        k -= 1
        num += w / (p - 2 + 2 * k)
        den += w
        if w < 1e-18 * den:
            break
    return num / den


def james_stein_risk(p, theta_norm, sigma):
    lam = (theta_norm / sigma) ** 2
    return sigma * sigma * (p - (p - 2) ** 2 * _inv_mean(p, lam))


def _log_lower_gamma_reg(a, x):
    """log P(a, x), regularised lower incomplete gamma, by the series
    P(a, x) = x^a e^-x / Gamma(a + 1) * sum_n x^n / ((a + 1) ... (a + n))."""
    term, total, n = 1.0, 1.0, 0
    while True:
        n += 1
        term *= x / (a + n)
        total += term
        if term < 1e-17 * total:
            break
    return a * math.log(x) - x - math.lgamma(a + 1) + math.log(total)


def _P(nu, c):
    return math.exp(_log_lower_gamma_reg(nu / 2.0, c / 2.0))


def james_stein_plus_risk(p, theta_norm, sigma):
    lam = (theta_norm / sigma) ** 2
    c = p - 2.0
    mu = lam / 2.0
    A = B = 0.0
    k = 0
    while True:
        logw = -mu + (k * math.log(mu) if mu > 0 else 0.0) - math.lgamma(k + 1)
        if mu == 0 and k > 0:
            break
        nu = p + 2 * k                           # A: S ~ chi2_{p + 2k}
        if _log_lower_gamma_reg((nu - 2) / 2.0, c / 2.0) < -690:
            break
        a_k = nu * _P(nu + 2, c) - 2 * c * _P(nu, c) + c * c * _P(nu - 2, c) / (nu - 2)
        nb = nu + 2                              # B: S ~ chi2_{p + 2 + 2k}
        b_k = _P(nb, c) - c * _P(nb - 2, c) / (nb - 2)
        w = math.exp(logw)
        A += w * a_k
        B += w * b_k
        k += 1
    r_plus = (p - c * c * _inv_mean(p, lam)) - A + 2 * lam * B
    return sigma * sigma * r_plus
