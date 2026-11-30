"""Hayashi-Yoshida covariance for asynchronously observed prices, and the previous-tick estimator it replaces.

Each series' increments live on its own intervals I_i = (t_{i-1}, t_i] and J_j = (s_{j-1}, s_j]. HY sums the product
of every pair of increments whose intervals overlap (t_{i-1} < s_j and s_{j-1} < t_i):
    HY = sum_{i,j} da_i db_j 1{I_i and J_j overlap}.
If both prices are a correlated Brownian motion observed at times independent of the prices, the expected value of a
product is rho sigma_a sigma_b |I_i n J_j|, and the overlaps of all pairs tile the common span, so HY is unbiased
for the integrated covariance, with no sampling grid and no interpolation.
Two-pointer sweep: the J's overlapping I_i are a contiguous run starting at the first j with s_j > t_{i-1}; that
start only moves forward, and each overlapping pair is visited once (there are at most n + m of them).

Previous tick: on each grid point g, take each series' last price at or before g (grid points before either series'
first trade are dropped) and sum products of consecutive changes. Intervals with no trade in one series contribute
zero, which biases the covariance toward 0 on fine grids (the Epps effect).

Time O(n + m) for HY, O(n + m + G) for previous tick. Space O(1) beyond the input.
"""
import math


def hy_cov(times_a, prices_a, times_b, prices_b):
    n, m = len(times_a), len(times_b)
    total, j0 = [], 1
    for i in range(1, n):
        lo, hi = times_a[i - 1], times_a[i]
        while j0 < m and times_b[j0] <= lo:
            j0 += 1
        da = prices_a[i] - prices_a[i - 1]
        j = j0
        while j < m and times_b[j - 1] < hi:
            total.append(da * (prices_b[j] - prices_b[j - 1]))
            j += 1
    return math.fsum(total)


def hy_corr(times_a, prices_a, times_b, prices_b):
    va = math.fsum((b - a) ** 2 for a, b in zip(prices_a, prices_a[1:]))
    vb = math.fsum((b - a) ** 2 for a, b in zip(prices_b, prices_b[1:]))
    if va == 0 or vb == 0:
        return None
    return hy_cov(times_a, prices_a, times_b, prices_b) / math.sqrt(va * vb)


def previous_tick_cov(times_a, prices_a, times_b, prices_b, grid):
    ia = ib = -1
    pts = []
    for g in grid:
        while ia + 1 < len(times_a) and times_a[ia + 1] <= g:
            ia += 1
        while ib + 1 < len(times_b) and times_b[ib + 1] <= g:
            ib += 1
        if ia >= 0 and ib >= 0:
            pts.append((prices_a[ia], prices_b[ib]))
    return math.fsum((a2 - a1) * (b2 - b1) for (a1, b1), (a2, b2) in zip(pts, pts[1:]))
