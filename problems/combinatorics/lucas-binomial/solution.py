"""Binomial coefficients modulo a prime: Lucas' theorem and Kummer's theorem.

Lucas. Write n = sum n_i p^i and k = sum k_i p^i in base p. In F_p[x], (1 + x)^p = 1 + x^p (the middle binomial
coefficients C(p, j) are divisible by p), so (1 + x)^n = prod_i (1 + x^{p^i})^{n_i}. The coefficient of x^k picks
x^{k_i p^i} from the i-th factor, uniquely by base-p digits:
    C(n, k) = prod_i C(n_i, k_i)   (mod p),     with C(a, b) = 0 when b > a.
Each small binomial uses factorials and inverse factorials mod p, precomputed once: O(p + log_p n).

Non-zero entries of row n: C(n, k) is non-zero mod p iff k_i <= n_i for every digit, so there are prod (n_i + 1).

Kummer (follow-up). The exponent of p in C(n, k) is the number of carries when adding k and n - k in base p.
(From Legendre, v_p(m!) = (m - s_p(m)) / (p - 1) with s_p the digit sum, and each carry lowers the digit sum by p - 1.)

Time O(p) once plus O(log_p n) per query; space O(p).
"""


def _tables(p):
    fact = [1] * p
    for i in range(1, p):
        fact[i] = fact[i - 1] * i % p
    inv = [1] * p
    inv[p - 1] = pow(fact[p - 1], p - 2, p)
    for i in range(p - 1, 0, -1):
        inv[i - 1] = inv[i] * i % p
    return fact, inv


def binom_mod(n, k, p):
    if k < 0 or k > n:
        return 0
    fact, inv = _tables(p)
    out = 1
    while n or k:
        a, b = n % p, k % p
        if b > a:
            return 0
        out = out * fact[a] % p * inv[b] % p * inv[a - b] % p
        n //= p
        k //= p
    return out


def row_nonzero(n, p):
    out = 1
    while n:
        out *= n % p + 1
        n //= p
    return out


def binom_valuation(n, k, p):
    if k < 0 or k > n:
        return None
    a, b, carry, count = k, n - k, 0, 0
    while a or b or carry:
        s = a % p + b % p + carry
        carry = 1 if s >= p else 0
        count += carry
        a //= p
        b //= p
    return count
