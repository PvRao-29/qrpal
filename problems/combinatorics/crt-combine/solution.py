"""Modular inverses and the Chinese remainder theorem for moduli that need not be coprime.

Extended Euclid finds integers u, v with a u + m v = g = gcd(a, m). If g = 1 then a u = 1 (mod m), so u mod m is the
inverse; if g > 1 every multiple of a is a multiple of g mod m and 1 is not reachable: no inverse.

Two congruences x = r1 (mod m1), x = r2 (mod m2). Write x = r1 + m1 t. Then m1 t = r2 - r1 (mod m2), which is solvable
iff g = gcd(m1, m2) divides r2 - r1; dividing through, t = ((r2 - r1)/g) * inv(m1/g mod m2/g) (mod m2/g). The
combined congruence is x = r1 + m1 t (mod lcm = m1 m2 / g). Fold the list one congruence at a time.

Follow-up: H_n = sum 1/i mod p without n inverses. Keep the running sum as a fraction a/b (mod p):
a/b + 1/i = (a i + b) / (b i), so the loop is two multiplications per term and one inverse at the end (b is a product
of numbers below p, so it is invertible).

Time O(sum log m_i) big-integer steps for crt, O(log m) for one inverse, O(n) for the harmonic sum; space O(1).
"""


def _egcd(a, b):
    x0, x1, y0, y1 = 1, 0, 0, 1
    while b:
        q, a, b = a // b, b, a % b
        x0, x1 = x1, x0 - q * x1
        y0, y1 = y1, y0 - q * y1
    return a, x0, y0


def mod_inverse(a, m):
    g, u, _ = _egcd(a % m, m)
    if g != 1:
        return 0 if m == 1 else None
    return u % m


def crt(residues, moduli):
    x, L = 0, 1
    for r, m in zip(residues, moduli):
        g, u, _ = _egcd(L, m)
        d = r - x
        if d % g:
            return None
        step = m // g
        t = (d // g) * u % step
        x += L * t
        L *= step
        x %= L
    return [x, L]


def harmonic_mod(n, p):
    a, b = 0, 1
    for i in range(1, n + 1):
        a = (a * i + b) % p
        b = b * i % p
    return a * pow(b, p - 2, p) % p
