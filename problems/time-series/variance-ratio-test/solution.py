"""Lo-MacKinlay variance ratio with overlapping k-period returns, and its homoskedastic z-statistic.

With T returns, mean mu:
    sigma_a^2 = sum (r_t - mu)^2 / (T - 1)
    sigma_c^2 = sum over the T - k + 1 windows of (window sum - k mu)^2 / m,   m = k (T - k + 1) (1 - k/T)
    VR(k)     = sigma_c^2 / sigma_a^2

Why m: under i.i.d. returns with variance s^2, a window sum minus k * mu has variance
k s^2 - 2k * (k s^2 / T) + k^2 * s^2 / T = k s^2 (1 - k/T), and there are T - k + 1 windows, so dividing by m
makes sigma_c^2 unbiased for s^2, just as T - 1 does for sigma_a^2.

z = (VR - 1) / sqrt(2 (2k - 1)(k - 1) / (3 k T)) is asymptotically N(0, 1) under i.i.d. returns: VR - 1 is close to
2 * sum_{j<k} (1 - j/k) * rho_hat_j, and each sqrt(T) rho_hat_j is an independent N(0, 1) under the null.

The window sums come from prefix sums of the demeaned returns, c_t = sum_{i<=t} (r_i - mu): the window ending at t
is c_t - c_{t-k}. Demeaning first keeps the prefix sums small (they start and end at 0). Time O(T), space O(T).
"""
import math


def _ratio(returns, k):
    T = len(returns)
    if k < 1 or k >= T or max(returns) == min(returns):
        return None
    mu = sum(returns) / T
    d = [r - mu for r in returns]
    var_a = sum(v * v for v in d) / (T - 1)
    c = [0.0]
    for v in d:
        c.append(c[-1] + v)
    m = k * (T - k + 1) * (1 - k / T)
    var_c = sum((c[t] - c[t - k]) ** 2 for t in range(k, T + 1)) / m
    return var_c / var_a


def variance_ratio(returns, k):
    return _ratio(returns, k)


def vr_z_stat(returns, k):
    vr = _ratio(returns, k)
    if vr is None or k < 2:
        return None
    T = len(returns)
    return (vr - 1) / math.sqrt(2 * (2 * k - 1) * (k - 1) / (3 * k * T))
