import math


def van_der_corput(n: int, base: int) -> float:
    """The radical inverse of n in the given base: its digits mirrored about the radix point."""
    pass


def halton(n: int, dims: int) -> list:
    """The Halton points with indices 1..n in dims dimensions, bases 2, 3, 5, 7, ... (the first dims primes)."""
    pass


def star_discrepancy(xs: list) -> float:
    """sup over t in [0, 1] of |#{x_i < t} / N - t|."""
    pass


def halton_correlation(n: int, d1: int, d2: int) -> float:
    """Follow-up: Pearson correlation of coordinates d1 and d2 (0-based) over Halton points 1..n."""
    pass
