"""Independent oracle for binomials mod p, without Lucas or Kummer.

- n <= 3000: math.comb, reduced mod p; the p-adic valuation by repeated division; the row count by checking every k.
- Huge n with min(k, n - k) <= 5000: the product C(n, k) = prod_{i<k} (n - i)/(i + 1) taken factor by factor, splitting
  every factor into its power of p and a unit; the units are multiplied mod p (inverting the denominators by Fermat),
  and the answer is 0 when more p's sit in the numerator than in the denominator.
- binom_valuation for huge inputs: Legendre's formula v_p(m!) = sum_i floor(m / p^i), giving
  v_p(n!) - v_p(k!) - v_p((n-k)!).
- row_nonzero for huge n: a digit DP over k <= n in base p, counting the k that never need a carry when n - k is
  added back (each digit of k at most the matching digit of n, with a tight/loose flag for k <= n).
"""
import math


def _split(x, p):
    e = 0
    while x % p == 0:
        x //= p
        e += 1
    return e, x


def binom_mod(n, k, p):
    if k < 0 or k > n:
        return 0
    if n <= 3000:
        return math.comb(n, k) % p
    k = min(k, n - k)
    if k > 5000:
        return None
    e, unit = 0, 1
    for i in range(k):
        a, ua = _split(n - i, p)
        b, ub = _split(i + 1, p)
        e += a - b
        unit = unit * (ua % p) % p * pow(ub % p, p - 2, p) % p
    return 0 if e > 0 else unit


def row_nonzero(n, p):
    if n <= 3000:
        return sum(1 for k in range(n + 1) if math.comb(n, k) % p)
    digits = []
    m = n
    while m:
        digits.append(m % p)
        m //= p
    digits.reverse()
    # ways[tight]: number of digit prefixes of k with every digit <= n's digit (so no carry), tight = equal so far
    ways = {True: 1, False: 0}
    for d in digits:
        nxt = {True: 0, False: 0}
        for tight, w in ways.items():
            if not w:
                continue
            for x in range(d + 1):        # a digit of k above n's digit would force a carry
                nxt[tight and x == d] += w
        ways = nxt
    return ways[True] + ways[False]


def _legendre(m, p):
    out, q = 0, p
    while q <= m:
        out += m // q
        q *= p
    return out


def binom_valuation(n, k, p):
    if k < 0 or k > n:
        return None
    if n <= 3000:
        return _split(math.comb(n, k), p)[0]
    return _legendre(n, p) - _legendre(k, p) - _legendre(n - k, p)


def covers(t):
    if t["call"] == "binom_mod":
        n, k = t["args"][0], t["args"][1]
        return n <= 3000 or k < 0 or k > n or min(k, n - k) <= 5000
    return True
