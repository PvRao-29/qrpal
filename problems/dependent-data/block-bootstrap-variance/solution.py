"""Exact moments of the moving-block (and circular-block) bootstrap mean, without resampling.

The resampled series is k = ceil(n / b) blocks with i.i.d. uniform starts, truncated to n values, so the last
block contributes only its first r = n - (k - 1) b values. Writing S_len(i) = x_i + ... + x_{i+len-1},
    n xbar* = S_b(I_1) + ... + S_b(I_{k-1}) + S_r(I_k),
a sum of independent terms. Hence, with mean and (population) variance taken over the N equally likely starts,
    E*[xbar*]   = ((k - 1) mean S_b + mean S_r) / n
    Var*[xbar*] = ((k - 1) var S_b + var S_r) / n^2.
Moving blocks: starts 0..n-b (N = n - b + 1). Values near the ends sit in fewer blocks, so E*[xbar*] is not xbar
in general. Circular blocks: N = n starts, indices taken mod n; every value is in exactly b blocks, E* = xbar.

Numerics: everything is computed on deviations from xbar (variance is shift invariant), so a series sitting at a
level of 10^6 does not lose its digits to E[S^2] - E[S]^2. Window sums by prefix sums: O(n) time and space.
"""
import math


def _window_stats(d, length, starts, circular):
    """Mean and population variance of S_length(i) over i in range(starts)."""
    n = len(d)
    ext = d + d[:length] if circular else d
    pre = [0.0]
    for v in ext:
        pre.append(pre[-1] + v)
    sums = [pre[i + length] - pre[i] for i in range(starts)]
    m = math.fsum(sums) / starts
    return m, math.fsum((s - m) ** 2 for s in sums) / starts


def _moments(xs, b, circular):
    n = len(xs)
    if b < 1 or b > n:
        return None
    c = math.fsum(xs) / n
    d = [x - c for x in xs]
    k = -(-n // b)
    r = n - (k - 1) * b
    N = n if circular else n - b + 1
    mb, vb = _window_stats(d, b, N, circular)
    mr, vr = _window_stats(d, r, N, circular)
    return c + ((k - 1) * mb + mr) / n, ((k - 1) * vb + vr) / (n * n)


def mbb_mean(xs, b):
    m = _moments(xs, b, False)
    return None if m is None else m[0]


def mbb_variance(xs, b):
    m = _moments(xs, b, False)
    return None if m is None else m[1]


def cbb_variance(xs, b):
    m = _moments(xs, b, True)
    return None if m is None else m[1]
