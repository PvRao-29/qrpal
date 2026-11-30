"""Independent oracle for fft.

- fft: the O(n^2) definition X_k = sum_j x_j e^{-2 pi i jk/n}, with the angle reduced exactly (jk mod n) before
  taking cos and sin, and every sum accumulated with math.fsum. For the 65,536-point test, where n^2 terms are too
  many, a different fast algorithm: recursive decimation in frequency (split the outputs into even and odd k,
  pre-multiply the second half by the twiddles), with Python complex numbers.
- convolve: Kronecker substitution with Python's exact integers: shift every coefficient to be non-negative,
  pack each sequence into one huge integer (one wide slot per coefficient), multiply, unpack, and undo the shift
  with the sums of the sequences. No floating point at all.
"""
import math


def _dif(x):
    n = len(x)
    if n == 1:
        return x
    h = n // 2
    tw = [complex(math.cos(2 * math.pi * k / n), -math.sin(2 * math.pi * k / n)) for k in range(h)]
    even = _dif([x[k] + x[k + h] for k in range(h)])                  # X_{2m}
    odd = _dif([(x[k] - x[k + h]) * tw[k] for k in range(h)])         # X_{2m+1}
    out = [0j] * n
    out[0::2], out[1::2] = even, odd
    return out


def fft(re, im):
    n = len(re)
    if n == 0 or n & (n - 1):
        return None
    if n > 4096:
        X = _dif([complex(a, b) for a, b in zip(re, im)])
        return [[z.real for z in X], [z.imag for z in X]]
    cs = [math.cos(2 * math.pi * m / n) for m in range(n)]
    sn = [math.sin(2 * math.pi * m / n) for m in range(n)]
    R, I = [], []
    for k in range(n):
        idx = [(j * k) % n for j in range(n)]
        # (x + iy)(c - is) = (xc + ys) + i(yc - xs)
        R.append(math.fsum([re[j] * cs[m] for j, m in enumerate(idx)] + [im[j] * sn[m] for j, m in enumerate(idx)]))
        I.append(math.fsum([im[j] * cs[m] for j, m in enumerate(idx)] + [-re[j] * sn[m] for j, m in enumerate(idx)]))
    return [R, I]


def convolve(a, b):
    if not a or not b:
        return []
    sa, sb = -min(0, min(a)), -min(0, min(b))
    A, B = [x + sa for x in a], [x + sb for x in b]          # non-negative
    bound = max(max(A), 1) * max(max(B), 1) * min(len(A), len(B)) + 1
    w = bound.bit_length() + 1
    pa = sum(x << (w * i) for i, x in enumerate(A))
    pb = sum(x << (w * i) for i, x in enumerate(B))
    prod = pa * pb
    m = len(a) + len(b) - 1
    mask = (1 << w) - 1
    c = [(prod >> (w * k)) & mask for k in range(m)]
    # (a_j + sa)(b_l + sb) summed: c_k = conv_k + sa * Bsum_k + sb * Asum_k - sa * sb * count_k, where the partial
    # sums run over the overlapping index range; undo it directly
    pre_a = [0]
    for x in a:
        pre_a.append(pre_a[-1] + x)
    pre_b = [0]
    for x in b:
        pre_b.append(pre_b[-1] + x)
    out = []
    for k in range(m):
        lo, hi = max(0, k - len(b) + 1), min(k, len(a) - 1)          # j range in a
        cnt = hi - lo + 1
        sum_a = pre_a[hi + 1] - pre_a[lo]
        sum_b = pre_b[k - lo + 1] - pre_b[k - hi]                    # b indices k - hi .. k - lo
        out.append(c[k] - sa * sum_b - sb * sum_a - sa * sb * cnt)
    return out


def check(ref):
    """Parseval: sum |X_k|^2 = n sum |x_k|^2; and the transform of a unit impulse is all ones."""
    import random
    rng = random.Random(17)
    fails = []
    for n in (1, 2, 8, 64, 512):
        x = [rng.uniform(-1, 1) for _ in range(n)]
        y = [rng.uniform(-1, 1) for _ in range(n)]
        R, I = ref["fft"](x, y)
        lhs = math.fsum(r * r + i * i for r, i in zip(R, I))
        rhs = n * math.fsum(a * a + b * b for a, b in zip(x, y))
        if abs(lhs - rhs) > 1e-10 * rhs:
            fails.append(f"Parseval fails at n = {n}")
        R, I = ref["fft"]([1.0] + [0.0] * (n - 1), [0.0] * n)
        if any(abs(r - 1) > 1e-15 or abs(i) > 1e-15 for r, i in zip(R, I)):
            fails.append(f"the impulse does not transform to ones at n = {n}")
    return fails
