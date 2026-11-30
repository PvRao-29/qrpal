"""Maximum likelihood for four families.

Bernoulli: l(p) = k log p + (n - k) log(1 - p) with k = sum(xs). l'(p) = k / p - (n - k) / (1 - p) = 0
gives p = k / n.

Exponential: l(lam) = n log lam - lam * sum(xs). l'(lam) = n / lam - sum(xs) = 0 gives lam = n / sum(xs),
one over the sample mean.

Normal: l(mu, sigma) = -(n / 2) log(2 pi) - n log sigma - sum (x - mu)^2 / (2 sigma^2).
d/dmu = 0 gives mu = xbar; d/dsigma = -n / sigma + sum (x - xbar)^2 / sigma^3 = 0 gives
sigma^2 = sum (x - xbar)^2 / n. Dividing by n makes it biased: E = (n - 1) / n * sigma^2.

Uniform[0, theta]: L(theta) = theta^-n if theta >= max(xs), else 0. It is decreasing wherever it is
positive, so the maximum sits at the boundary theta = max(xs). No derivative vanishes there.

Time O(n), space O(1).
"""
import math


def mle_bernoulli(xs):
    if not xs:
        return None
    return sum(xs) / len(xs)


def mle_exponential(xs):
    if not xs:
        return None
    return len(xs) / sum(xs)


def mle_normal(xs):
    if not xs:
        return None
    n = len(xs)
    mu = sum(xs) / n
    return [mu, sum((x - mu) ** 2 for x in xs) / n]


def normal_loglik(xs, mu, sigma):
    n = len(xs)
    ss = sum((x - mu) ** 2 for x in xs)
    return -0.5 * n * math.log(2.0 * math.pi) - n * math.log(sigma) - ss / (2.0 * sigma * sigma)


def mle_uniform_width(xs):
    if not xs:
        return None
    return float(max(xs))
