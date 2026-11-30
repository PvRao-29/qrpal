"""Necklaces and bracelets by Burnside's lemma: the number of orbits is the average number of fixed colourings.

Rotations. Rotation by r positions splits the n beads into gcd(n, r) cycles of length n / gcd(n, r); a colouring
is fixed iff each cycle is one colour: k^gcd(n, r) colourings. Group the r by d = n / gcd(n, r): exactly phi(d) of
them have that value, so
    necklaces(n, k) = (1/n) sum_{d | n} phi(d) k^{n/d}.

Reflections (n of them). n odd: every reflection fixes one bead and pairs the others: k^{(n+1)/2}. n even: half the
reflections pass through two beads (k^{n/2 + 1}) and half through two gaps (k^{n/2}). Averaging over all 2n
symmetries:
    bracelets = necklaces / 2 + k^{(n+1)/2} / 2                 (n odd)
    bracelets = necklaces / 2 + (k + 1) k^{n/2} / 4             (n even).

Fixed counts (follow-up). A rotation whose cycles have length L = d fixes a colouring with counts c_i iff L divides
every c_i; it then fixes multinomial(n/L; c_1/L, ..., c_m/L) of them. So, with g = gcd(c_i),
    (1/n) sum_{d | g} phi(d) (n/d)! / prod (c_i/d)!.

Time: O(sqrt n) to find divisors, O(number of divisors) big-integer powers; space O(1).
"""
import math


def _divisors(n):
    small, large = [], []
    d = 1
    while d * d <= n:
        if n % d == 0:
            small.append(d)
            if d * d != n:
                large.append(n // d)
        d += 1
    return small + large[::-1]


def _phi(n):
    out, m, p = n, n, 2
    while p * p <= m:
        if m % p == 0:
            while m % p == 0:
                m //= p
            out -= out // p
        p += 1
    if m > 1:
        out -= out // m
    return out


def necklaces(n, k):
    return sum(_phi(d) * k ** (n // d) for d in _divisors(n)) // n


def bracelets(n, k):
    rot = sum(_phi(d) * k ** (n // d) for d in _divisors(n))          # sum over the n rotations
    if n % 2:
        ref = n * k ** ((n + 1) // 2)
    else:
        ref = (n // 2) * (k ** (n // 2 + 1) + k ** (n // 2))
    return (rot + ref) // (2 * n)


def _multinomial(parts):
    out, total = 1, 0
    for c in parts:
        total += c
        out *= math.comb(total, c)
    return out


def necklaces_with_counts(counts):
    n = sum(counts)
    g = 0
    for c in counts:
        g = math.gcd(g, c)
    total = sum(_phi(d) * _multinomial([c // d for c in counts]) for d in _divisors(g))
    return total // n
