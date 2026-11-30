"""James-Stein shrinkage of a vector of means.

Model: x ~ N(theta, sigma2 I_p), one noisy observation of each of p unrelated means, loss ||estimate - theta||^2.
The obvious estimate x has risk p sigma2. James-Stein multiplies it by a data-dependent factor:

    delta(x) = (1 - (p - 2) sigma2 / ||x||^2) x.

Why p - 2. Among estimators (1 - b / ||x||^2) x, Stein's unbiased risk estimate is
    SURE(b) = p sigma2 + (b^2 - 2 b (p - 2) sigma2) / ||x||^2,
using E[(x - theta)' g(x)] = sigma2 E[div g(x)] with div(x / ||x||^2) = (p - 2) / ||x||^2. It is minimised at
b = (p - 2) sigma2 for every x, and the risk falls by (p - 2)^2 sigma2^2 E[1 / ||x||^2] > 0 whenever p >= 3.
Empirical Bayes reading: under theta ~ N(0, tau2 I) the posterior mean is (1 - sigma2 / (sigma2 + tau2)) x, and
since ||x||^2 ~ (sigma2 + tau2) chi2_p and E[1 / chi2_p] = 1 / (p - 2), (p - 2) sigma2 / ||x||^2 is an unbiased
estimate of the unknown factor sigma2 / (sigma2 + tau2).

Positive part. When ||x||^2 < (p - 2) sigma2 the factor is negative and the plain estimate flips the sign of x;
clipping the factor at zero, max(0, .), lowers the risk further.

Towards the grand mean. Shrinking towards the sample average xbar spends one degree of freedom on xbar: the
residuals have sum of squares ~ sigma2 chi2_{p-1} under the null, so the constant is p - 3:
    xbar + max(0, 1 - (p - 3) sigma2 / sum (x_i - xbar)^2) (x - xbar).

Time O(p), space O(p).
"""


def _factor(c, s):
    return 1.0 - c / s


def james_stein(x, sigma2):
    p = len(x)
    s = sum(v * v for v in x)
    if s == 0:
        return None
    f = _factor((p - 2) * sigma2, s)
    return [f * v for v in x]


def james_stein_plus(x, sigma2):
    p = len(x)
    s = sum(v * v for v in x)
    if s == 0:
        return [0.0] * p
    f = max(0.0, _factor((p - 2) * sigma2, s))
    return [f * v for v in x]


def james_stein_to_mean(x, sigma2):
    p = len(x)
    m = sum(x) / p
    d = [v - m for v in x]
    s = sum(v * v for v in d)
    if s == 0:
        return [m] * p
    f = max(0.0, _factor((p - 3) * sigma2, s))
    return [m + f * v for v in d]
