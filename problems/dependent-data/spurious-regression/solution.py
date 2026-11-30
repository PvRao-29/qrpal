"""Regressing a random walk on an unrelated regressor: what OLS reports versus what is true.

y_t = y_0 + e_1 + ... + e_t (t = 1..n), e i.i.d. N(0, sigma^2), independent of the regressor path x. The intercept
absorbs y_0, so take y_0 = 0: Cov(y_s, y_t) = sigma^2 min(s, t) =: sigma^2 Sigma_st.

Slope. bhat = xt'y / Sxx with xt = x - xbar, Sxx = xt'xt, so Var(bhat | x) = sigma^2 xt' Sigma xt / Sxx^2. Because
min(s, t) = #{k : k <= s, k <= t}, xt' Sigma xt = sum_k (sum_{t >= k} xt_t)^2 =: Q, a sum of squared tail sums: O(n).

What OLS reports. E[RSS | x] = sigma^2 tr((I - H) Sigma) with H the projection on [1, x] = P_1 + P_xt:
    tr(Sigma) = n(n+1)/2,  tr(P_1 Sigma) = 1'Sigma 1 / n = (n+1)(2n+1)/6,  tr(P_xt Sigma) = Q / Sxx,
so E[RSS] = sigma^2 ((n^2 - 1)/6 - Q/Sxx) and the naive variance is E[RSS]/(n-2)/Sxx.

Both random walks (follow-up). With A = M Sigma (M the centring matrix), Sxx = x'Mx, Sxy = x'My, and Gaussian steps:
    E[Sxx] = s_x^2 tr(A) = s_x^2 (n^2 - 1)/6
    E[Sxx^2] = s_x^4 (2 tr(A^2) + tr(A)^2)
    E[Sxy^2] = s_x^2 s_y^2 tr(A^2),        tr(A^2) = (n^2 - 1)(2 n^2 + 7)/180.
E[Sxy^2] / E[Sxx]^2 -> 2/5: the slope's spread does not shrink with n, so its t-statistic grows like sqrt(n).

Time O(n), space O(n); the follow-up is O(1) in exact integer arithmetic.
"""
import math
from fractions import Fraction


def _parts(xs):
    n = len(xs)
    if n < 3:
        return None
    m = math.fsum(xs) / n
    d = [x - m for x in xs]
    sxx = math.fsum(v * v for v in d)
    if sxx == 0 or max(xs) == min(xs):
        return None
    tail, q = 0.0, []
    for v in reversed(d):
        tail += v
        q.append(tail * tail)
    # the full tail (k = 1) is sum(d) = 0 up to rounding; drop it
    Q = math.fsum(q[:-1])
    return n, sxx, Q


def rw_slope_variance(xs, sigma):
    p = _parts(xs)
    if p is None:
        return None
    n, sxx, Q = p
    return sigma * sigma * Q / (sxx * sxx)


def rw_naive_variance(xs, sigma):
    p = _parts(xs)
    if p is None:
        return None
    n, sxx, Q = p
    return sigma * sigma * ((n * n - 1) / 6 - Q / sxx) / ((n - 2) * sxx)


def rw_variance_ratio(xs):
    p = _parts(xs)
    if p is None:
        return None
    n, sxx, Q = p
    return (n - 2) * Q / (sxx * (n * n - 1) / 6 - Q)


def rw_moments(n, sigma_x, sigma_y):
    t1 = Fraction(n * n - 1, 6)
    t2 = Fraction((n * n - 1) * (2 * n * n + 7), 180)
    vx, vy = sigma_x * sigma_x, sigma_y * sigma_y
    return [vx * float(t1), vx * vx * float(2 * t2 + t1 * t1), vx * vy * float(t2)]
