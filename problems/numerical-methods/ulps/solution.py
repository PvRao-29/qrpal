"""Next double, ulp and ulp distance from the bit pattern; directed rounding of p/q.

A finite double's 64-bit pattern, read as an integer, is ordered like the numbers for positive doubles (the
exponent sits above the fraction, so bigger exponent or bigger fraction means bigger number), and adding 1 to the
pattern gives the next double up, also across a binade boundary and out of the subnormals. For negative doubles
the pattern is sign-magnitude, so moving up means moving the magnitude down: subtract 1 from the pattern.

Map every double to a signed "ordinal": k(x) = bits(x) for x >= +0 and k(x) = -(bits(x) without its sign) for
x <= -0. Then -0.0 and +0.0 both map to 0, and next_up(x) is the double with ordinal k(x) + 1.

round_up_div: y = p / q is correctly rounded; if Fraction(y) < p/q exactly, the answer is next_up(y).

Time and space O(1) (O(size of p and q) for the exact comparison).
"""
import struct
from fractions import Fraction

_SIGN = 1 << 63
_MASK = _SIGN - 1


def _bits(x):
    return struct.unpack('<q', struct.pack('<d', x))[0]


def _ordinal(x):
    b = _bits(float(x))
    return b if b >= 0 else -(b & _MASK)


def _from_ordinal(k):
    b = k if k >= 0 else (-k) | _SIGN
    return struct.unpack('<d', struct.pack('<Q', b))[0]


def next_up(x: float) -> float:
    return _from_ordinal(_ordinal(x) + 1)


def ulp(x: float) -> float:
    x = abs(float(x))
    return next_up(x) - x


def ulp_distance(a: float, b: float) -> int:
    return abs(_ordinal(a) - _ordinal(b))


def round_up_div(p: int, q: int) -> float:
    y = p / q
    return y if Fraction(y) >= Fraction(p, q) else next_up(y)
