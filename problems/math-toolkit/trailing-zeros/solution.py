"""Trailing zeros of n!.

A trailing zero in base 10 is a factor of 10 = 2 * 5. Factors of 2 are plentiful, so count factors of 5:
every multiple of 5 contributes one, every multiple of 25 one more, and so on (Legendre's formula):

    v_p(n!) = floor(n / p) + floor(n / p^2) + floor(n / p^3) + ...

General base: write base = prod p_i^e_i. One trailing zero uses e_i copies of each p_i, so the number of zeros is

    min over i of  floor( v_{p_i}(n!) / e_i ).

Any prime can be the binding one once exponents are involved (base 16 needs four 2s per zero).

Time O(log n) for base 10; O(sqrt(base) + log(base) * log(n)) in general. Space O(1).
"""


def _legendre(n, p):
    """Exponent of the prime p in n!."""
    e = 0
    while n:
        n //= p
        e += n
    return e


def trailing_zeros(n: int) -> int:
    return _legendre(n, 5)


def trailing_zeros_base(n: int, base: int) -> int:
    best = None
    p = 2
    while p * p <= base:
        if base % p == 0:
            e = 0
            while base % p == 0:
                base //= p
                e += 1
            zeros = _legendre(n, p) // e
            best = zeros if best is None else min(best, zeros)
        p += 1
    if base > 1:                                     # one prime factor above the square root is left
        zeros = _legendre(n, base)
        best = zeros if best is None else min(best, zeros)
    return best
