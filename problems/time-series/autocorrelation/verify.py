"""Independent oracle for autocorrelation.

- autocorr: the statement's estimator from raw sums in exact fractions, without forming deviations:
      numerator = sum_{t>=l} x_t x_{t-l} - m (sum_{t>=l} x_t + sum_{t<n-l} x_t) + (n - l) m^2,
      denominator = sum x_t^2 - n m^2;
- variance_ratio: from the covariance of the sum directly, Var(r_1 + ... + r_k) / v = k + 2 sum_{j=1}^{k-1} (k - j)
  rho^j, divided by k, summed term by term in 50-digit decimals (no closed form); annualised_vol from it.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F


def autocorr(xs, lag):
    n = len(xs)
    if lag >= n:
        return None
    X = [F(x) for x in xs]
    m = sum(X) / n
    den = sum(x * x for x in X) - n * m * m
    if den == 0:
        return None
    num = (sum(X[t] * X[t - lag] for t in range(lag, n)) - m * (sum(X[lag:]) + sum(X[:n - lag]))
           + (n - lag) * m * m)
    return float(num / den)


def _vr(rho, k):
    r = D(repr(float(rho)))
    total, p = D(k), D(1)
    for j in range(1, k):
        p *= r
        total += 2 * (k - j) * p
    return total / k


def variance_ratio(rho, k):
    with localcontext() as c:
        c.prec = 50
        return float(_vr(rho, k))


def annualised_vol(daily_vol, rho, k):
    with localcontext() as c:
        c.prec = 50
        return float(D(repr(float(daily_vol))) * (k * _vr(rho, k)).sqrt())
