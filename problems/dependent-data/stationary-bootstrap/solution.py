"""The stationary bootstrap: exact variance of the resampled mean, and how long the blocks must be.

Resampling. I_0 is uniform on the circle 0..n-1; afterwards, with probability p a new uniform index, otherwise
I_t = I_{t-1} + 1 (mod n). Every I_t is uniform, so E*[xbar*] = xbar.

Covariance. Fix s < t = s + j. If no restart happens at steps s+1..t (probability q^j, q = 1 - p), then
I_t = I_s + j and E*[d_{I_s} d_{I_s + j}] = c_j, the circular autocovariance (1/n) sum_t d_t d_{t+j mod n}. If any
restart happens, I_t is a fresh uniform independent of I_s and the covariance is 0. So Cov*(X*_s, X*_t) = q^j c_j and
    Var*[xbar*] = (1/n) [c_0 + 2 sum_{j=1}^{n-1} (1 - j/n) q^j c_j]:
a kernel estimate of the long-run variance with weights q^j (1 - j/n). Terms with q^j below 1e-18 are dropped.

Population version (AR(1), large n): sum_j q^|j| gamma_j / sum_j gamma_j = ((1 + q phi)/(1 - q phi)) ((1 - phi)/(1 + phi)).
Solving ratio = target for q gives the mean block length 1/p; in closed form, without cancellation,
    1/p = phi (target (1 + phi) + 1 - phi) / ((1 - phi)(1 + phi)(1 - target)).

Time O(n J) with J <= n the number of lags kept, space O(n).
"""
import math


def sb_variance(xs, p):
    n = len(xs)
    if n == 0:
        return None
    m = math.fsum(xs) / n
    d = [x - m for x in xs]
    q = 1.0 - p
    total = math.fsum(v * v for v in d) / n
    w = 1.0
    for j in range(1, n):
        w *= q
        if w < 1e-18:
            break
        c = math.fsum(d[t] * d[(t + j) % n] for t in range(n)) / n
        total += 2.0 * (1.0 - j / n) * w * c
    return total / n


def sb_capture_ratio(phi, p):
    q = 1.0 - p
    return (1.0 + q * phi) / (1.0 - q * phi) * (1.0 - phi) / (1.0 + phi)


def sb_mean_block_for(phi, ratio):
    if ratio >= 1:
        return None
    if ratio <= (1.0 - phi) / (1.0 + phi):
        return 1.0
    return phi * (ratio * (1.0 + phi) + 1.0 - phi) / ((1.0 - phi) * (1.0 + phi) * (1.0 - ratio))
