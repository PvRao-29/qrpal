"""Independent oracle for ulps, without struct or bit patterns.

- next_up and ulp: math.nextafter and math.ulp from the standard library;
- ulp_distance: count doubles by arithmetic. For x >= 0 the number of non-negative doubles below x is
      x / 2^-1074                                   if x < 2^-1022 (subnormals are evenly spaced),
      2^52 + (E + 1022) 2^52 + (x - 2^E) / 2^(E-52) otherwise, where 2^E <= x < 2^(E+1) (from math.frexp),
  because the subnormals (with zero) and every binade each hold 2^52 doubles. Computed in exact fractions.
- round_up_div: integer arithmetic. Find E with 2^E <= |p/q| < 2^(E+1) by comparing integers, take the spacing
  s = 2^(max(E, -1022) - 52) and round |p/q| / s up (for p/q > 0) or down (for p/q < 0) to an integer m;
  the answer is +-m * s.
"""
import math
from fractions import Fraction as Fr


def next_up(x):
    return math.nextafter(x, math.inf)


def ulp(x):
    return math.ulp(x)


def _count(x):
    x = abs(x)
    if x == 0:
        return 0
    if x < 2.0 ** -1022:
        return int(Fr(x) / Fr(2) ** -1074)
    m, e = math.frexp(x)
    E = e - 1
    return 2 ** 52 + (E + 1022) * 2 ** 52 + int((Fr(x) - Fr(2) ** E) / Fr(2) ** (E - 52))


def ulp_distance(a, b):
    ka = _count(a) * (1 if a > 0 else -1)
    kb = _count(b) * (1 if b > 0 else -1)
    return abs(ka - kb)


def round_up_div(p, q):
    v = Fr(p, q)
    if v == 0:
        return 0.0
    a = abs(v)
    E = a.numerator.bit_length() - a.denominator.bit_length()
    while Fr(2) ** E > a:
        E -= 1
    while Fr(2) ** (E + 1) <= a:
        E += 1
    s = Fr(2) ** (max(E, -1022) - 52)
    r = a / s
    m = -((-r.numerator) // r.denominator) if v > 0 else r.numerator // r.denominator
    return math.copysign(float(m * s), float(v))


def check(ref):
    """next_up agrees with math.nextafter on random bit patterns, and ulp_distance(x, next_up(x)) == 1."""
    import random
    import struct
    rng = random.Random(11)
    fails = []
    for _ in range(2000):
        x = struct.unpack('<d', struct.pack('<Q', rng.getrandbits(64)))[0]
        if x != x or abs(x) >= 1.7976931348623157e308:
            continue
        y = ref["next_up"](x)
        if y != math.nextafter(x, math.inf):
            fails.append(f"next_up({x!r}) = {y!r}")
            break
        if x != 0 and ref["ulp_distance"](x, y) != 1:
            fails.append(f"ulp_distance({x!r}, next_up) != 1")
            break
    return fails
