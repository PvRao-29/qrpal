"""Independent oracle for inverses and CRT, by factoring instead of extended Euclid.

- mod_inverse: brute-force search for m <= 10^5; otherwise Python's built-in pow(a, -1, m) (a separate
  implementation), with ValueError meaning "no inverse".
- crt: brute-force search over 0..L-1 when L <= 10^5. Otherwise factor every modulus (trial division by small
  primes, then Miller-Rabin and Pollard's rho, exact for numbers up to 10^18). For each prime p, the congruence with
  the highest power p^e dominates; every other congruence's residue mod its own power of p must agree with it, or
  there is no solution. The surviving prime-power congruences have coprime moduli and are combined by the textbook
  CRT sum  x = sum r_i (L / q_i) * inv(L / q_i mod q_i)  (mod L).
- harmonic_mod: the sum of pow(i, p - 2, p) over i (one Fermat inverse per term) for n <= 2 * 10^6.
"""
import math
import random


def mod_inverse(a, m):
    if m <= 10 ** 5:
        a %= m
        for x in range(m):
            if a * x % m == 1 % m:
                return x
        return None
    try:
        return pow(a, -1, m)
    except ValueError:
        return None


def _is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):     # deterministic below 3.3 * 10^24
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _rho(n, rng):
    if n % 2 == 0:
        return 2
    while True:
        c = rng.randrange(1, n)
        f = lambda v: (v * v + c) % n
        x = y = rng.randrange(2, n)
        d = 1
        while d == 1:
            x = f(x)
            y = f(f(y))
            d = math.gcd(abs(x - y), n)
        if d != n:
            return d


def _factor(n, out, rng):
    if n == 1:
        return
    for p in range(2, 1000):
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
    stack = [n] if n > 1 else []
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if _is_prime(m):
            out[m] = out.get(m, 0) + 1
            continue
        d = _rho(m, rng)
        stack += [d, m // d]


def crt(residues, moduli):
    L = 1
    for m in moduli:
        L = L * m // math.gcd(L, m)
    if L <= 10 ** 5:
        for x in range(L):
            if all((x - r) % m == 0 for r, m in zip(residues, moduli)):
                return [x, L]
        return None
    rng = random.Random(7)
    best = {}                                   # prime -> (exponent, residue mod p^exponent)
    conds = []
    for r, m in zip(residues, moduli):
        f = {}
        _factor(m, f, rng)
        for p, e in f.items():
            conds.append((p, e, r % p ** e))
            if p not in best or e > best[p][0]:
                best[p] = (e, r % p ** e)
    for p, e, r in conds:
        E, R = best[p]
        if R % p ** e != r:
            return None
    x = 0
    for p, (e, r) in best.items():
        q = p ** e
        M = L // q
        x += r * M * pow(M % q, -1, q)
    return [x % L, L]


def harmonic_mod(n, p):
    return sum(pow(i, p - 2, p) for i in range(1, n + 1)) % p


def covers(t):
    return t["call"] != "harmonic_mod" or t["args"][0] <= 2 * 10 ** 6
