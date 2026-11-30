"""Sample autocorrelation, and what autocorrelation does to multi-period risk.

autocorr: the standard estimator. One mean (the overall one) and one denominator (the full sum of squares):

    r(lag) = sum_{t=lag}^{n-1} (x_t - xbar)(x_{t-lag} - xbar) / sum_{t=0}^{n-1} (x_t - xbar)^2

variance_ratio: returns r_1..r_k with variance v and Corr(r_i, r_j) = rho^|i-j|.

    Var(r_1 + ... + r_k) = sum_i sum_j v * rho^|i-j| = v * (k + 2 * sum_{j=1}^{k-1} (k - j) * rho^j)

A lag of j occurs for k - j pairs. Dividing by k*v:

    VR(k) = 1 + 2 * sum_{j=1}^{k-1} (1 - j/k) * rho^j
          = (1 + rho) / (1 - rho)  -  2 * rho * (1 - rho^k) / (k * (1 - rho)^2)

(using sum rho^j = rho(1 - rho^(k-1))/(1 - rho) and sum j*rho^j in closed form). VR(1) = 1, VR(2) = 1 + rho, and
VR(k) -> (1 + rho) / (1 - rho) as k grows.

annualised_vol: sd of the k-period return = daily_vol * sqrt(k * VR(k)).

Time O(n) for autocorr, O(1) for the rest; space O(n) for the deviations.
"""
import math


def autocorr(xs, lag):
    n = len(xs)
    if lag >= n or max(xs) == min(xs):
        return None
    mean = sum(xs) / n
    d = [x - mean for x in xs]
    den = sum(v * v for v in d)
    if den == 0:
        return None
    return sum(d[t] * d[t - lag] for t in range(lag, n)) / den


def variance_ratio(rho, k):
    if rho == 1:
        return float(k)
    return (1 + rho) / (1 - rho) - 2 * rho * (1 - float(rho) ** k) / (k * (1 - rho) ** 2)


def annualised_vol(daily_vol, rho, k):
    return daily_vol * math.sqrt(k * variance_ratio(rho, k))
