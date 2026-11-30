"""Lattice paths below a diagonal (and inside a band), by reflection.

Track d = y - x along the path: each step is +1 (up) or -1 (right), n = a + b steps, ending at e = b - a. With N(h)
the number of unrestricted step sequences from 0 to h, N(h) = C(n, (n + h) / 2) (0 if the parity or range is off).

One barrier at d = t (t >= 1). A path that touches t: reflect its part before the first touch. Paths from 0 that
touch t and end at e correspond one-to-one to walks from 2t to e, which by symmetry number N(2t - e); in the grid
they are the paths from the reflected start (-t, t) to (a, b). Good paths: N(e) - N(2t - e) = C(a+b, a) - C(a+b, a+t), and 0 if
the endpoint itself is on or above the line (b >= a + t).

Band -s < d < t. Inclusion-exclusion over the alternating sequence of barriers touched (the André / reflection
principle iterated): reflections in the two lines generate translations by 2w, w = s + t, and
    good = sum_{k in Z} [ N(e + 2kw) - N(2t - e + 2kw) ].
Only |k| <= n / (2w) + 1 terms are non-zero.

Binomials mod the prime `mod` (> a + b) from factorial tables. Time O(a + b), space O(a + b).
"""


def _tables(n, mod):
    fact = [1] * (n + 1)
    for i in range(1, n + 1):
        fact[i] = fact[i - 1] * i % mod
    inv = [1] * (n + 1)
    inv[n] = pow(fact[n], mod - 2, mod)
    for i in range(n, 0, -1):
        inv[i - 1] = inv[i] * i % mod
    return fact, inv


def _walks(n, h, fact, inv, mod):
    """Number of +-1 walks of n steps from 0 to h."""
    if (n + h) % 2 or abs(h) > n:
        return 0
    u = (n + h) // 2
    return fact[n] * inv[u] % mod * inv[n - u] % mod


def paths_avoiding(a, b, t, mod):
    if b - a >= t:
        return 0
    n = a + b
    fact, inv = _tables(n, mod)
    e = b - a
    return (_walks(n, e, fact, inv, mod) - _walks(n, 2 * t - e, fact, inv, mod)) % mod


def paths_in_band(a, b, s, t, mod):
    e = b - a
    if not (-s < e < t):
        return 0
    n = a + b
    fact, inv = _tables(n, mod)
    w = s + t
    K = n // (2 * w) + 2
    total = 0
    for k in range(-K, K + 1):
        total += _walks(n, e + 2 * k * w, fact, inv, mod) - _walks(n, 2 * t - e + 2 * k * w, fact, inv, mod)
    return total % mod
