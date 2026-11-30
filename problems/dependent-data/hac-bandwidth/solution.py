"""HAC long-run variance with Bartlett, Parzen and quadratic-spectral kernels, and Andrews' AR(1) plug-in bandwidth.

Estimate. Omega_hat = g_0 + 2 sum_{j=1}^{n-1} k(j / S) g_j, with g_j the demeaned autocovariances (divisor n).

Bandwidth. Andrews minimises the asymptotic MSE of Omega_hat. For a kernel with k(x) = 1 - k_q |x|^q + ... near
0 the bias is -k_q S^-q sum_j |j|^q g_j and the variance is proportional to (S/n) int k^2, which gives
S* = c_k (alpha(q) n)^{1/(2q+1)}, alpha(q) = (sum_j |j|^q g_j / sum_j g_j)^2. q = 1 for Bartlett (c = 1.1447),
q = 2 for Parzen (2.6614) and QS (1.3221). Plug in an AR(1), g_j = g_0 rho^|j|:
    sum_j g_j         = g_0 (1 + rho) / (1 - rho)
    sum_j |j| g_j     = 2 g_0 rho / (1 - rho)^2
    sum_j j^2 g_j     = 2 g_0 rho (1 + rho) / (1 - rho)^3
so alpha(1) = 4 rho^2 / ((1 - rho)^2 (1 + rho)^2) and alpha(2) = 4 rho^2 / (1 - rho)^4.

QS kernel: k(x) = 3/a^2 (sin a / a - cos a), a = 6 pi x / 5; for small a its Taylor series
3 sum_{m>=1} (-1)^(m+1) 2m a^(2m-2) / (2m+1)! avoids the cancellation in sin a / a - cos a.

Time O(n L) where L is the number of lags with a non-zero weight (n for QS), space O(n).
"""
import math

C = {"bartlett": (1.1447, 1), "parzen": (2.6614, 2), "qs": (1.3221, 2)}


def kernel(name, x):
    x = abs(x)
    if name == "bartlett":
        return 1.0 - x if x <= 1 else 0.0
    if name == "parzen":
        if x <= 0.5:
            return 1.0 - 6.0 * x * x + 6.0 * x ** 3
        return 2.0 * (1.0 - x) ** 3 if x <= 1 else 0.0
    a = 1.2 * math.pi * x
    if a < 0.05:
        a2 = a * a
        return 1.0 - a2 / 10 + a2 * a2 / 280 - a2 ** 3 / 15120
    return 3.0 / (a * a) * (math.sin(a) / a - math.cos(a))


def _dev(u):
    m = math.fsum(u) / len(u)
    return [x - m for x in u]


def hac_lrv(u, kernel_name, bandwidth):
    n = len(u)
    d = _dev(u)
    total = math.fsum(x * x for x in d) / n
    reach = n - 1 if kernel_name == "qs" else min(n - 1, int(math.floor(bandwidth)))
    for j in range(1, reach + 1):
        w = kernel(kernel_name, j / bandwidth)
        if w:
            total += 2.0 * w * math.fsum(d[t] * d[t - j] for t in range(j, n)) / n
    return total


def andrews_bandwidth(u, kernel_name):
    n = len(u)
    if n < 3:
        return None
    d = _dev(u)
    den = math.fsum(x * x for x in d[:-1])
    if den == 0:
        return None
    rho = math.fsum(d[t] * d[t - 1] for t in range(1, n)) / den
    if abs(rho) >= 1:
        return None
    c, q = C[kernel_name]
    if q == 1:
        alpha = 4 * rho * rho / ((1 - rho) * (1 + rho)) ** 2
    else:
        alpha = 4 * rho * rho / (1 - rho) ** 4
    return c * (alpha * n) ** (1.0 / (2 * q + 1))


def hac_auto_se(u, kernel_name):
    s = andrews_bandwidth(u, kernel_name)
    if s is None:
        return None
    n = len(u)
    lrv = math.fsum(x * x for x in _dev(u)) / n if s == 0 else hac_lrv(u, kernel_name, s)
    if lrv < 0:
        return None
    return math.sqrt(lrv / n)
