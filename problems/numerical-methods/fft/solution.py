"""Radix-2 FFT and exact integer convolution.

DFT: X_k = sum_j x_j w^{jk}, w = e^{-2 pi i / n}. Split x into even and odd positions, E and O, each a DFT of
size n/2: X_k = E_k + w^k O_k and X_{k + n/2} = E_k - w^k O_k (since w^{n/2} = -1). That halves the work at every
level: O(n log n) instead of O(n^2).

This version is iterative: put x in bit-reversed order, then run log2 n passes of butterflies on blocks of size
2, 4, ..., n. Twiddles are computed directly as cos and sin of 2 pi k / size for each block size, never by repeated
multiplication by w (which accumulates an error that grows with n).

Convolution: (a * b)_k = sum_j a_j b_{k-j}. Zero-pad both to a power of two N >= len(a) + len(b) - 1, transform,
multiply pointwise, transform back (the inverse DFT is the forward DFT of the conjugate, conjugated, over N), and
round to the nearest integer. The rounding is exact as long as the floating-point error stays below 1/2, which
holds for the stated sizes.

Time O(n log n), space O(n).
"""
import math


def _fft(re, im, inverse=False):
    n = len(re)
    re, im = list(map(float, re)), list(map(float, im))
    j = 0
    for i in range(1, n):                        # bit-reversal permutation
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j |= bit
        if i < j:
            re[i], re[j] = re[j], re[i]
            im[i], im[j] = im[j], im[i]
    sign = 1.0 if inverse else -1.0
    size = 2
    while size <= n:
        half = size // 2
        tw = [(math.cos(2 * math.pi * k / size), sign * math.sin(2 * math.pi * k / size)) for k in range(half)]
        for start in range(0, n, size):
            for k in range(half):
                wr, wi = tw[k]
                a, b = start + k, start + k + half
                tr = wr * re[b] - wi * im[b]
                ti = wr * im[b] + wi * re[b]
                re[b], im[b] = re[a] - tr, im[a] - ti
                re[a], im[a] = re[a] + tr, im[a] + ti
        size *= 2
    return re, im


def fft(re: list, im: list) -> list:
    n = len(re)
    if n == 0 or n & (n - 1):
        return None
    r, i = _fft(re, im)
    return [r, i]


def convolve(a: list, b: list) -> list:
    if not a or not b:
        return []
    m = len(a) + len(b) - 1
    N = 1
    while N < m:
        N *= 2
    ar, ai = _fft(a + [0] * (N - len(a)), [0.0] * N)
    br, bi = _fft(b + [0] * (N - len(b)), [0.0] * N)
    pr = [x * u - y * v for x, y, u, v in zip(ar, ai, br, bi)]
    pi = [x * v + y * u for x, y, u, v in zip(ar, ai, br, bi)]
    r, _ = _fft(pr, pi, inverse=True)
    return [int(round(x / N)) for x in r[:m]]
