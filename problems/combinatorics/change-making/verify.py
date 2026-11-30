"""Independent oracle for change-making, by three routes that are not the coin-by-coin DP.

- Brute force (amount <= 60): recursive enumeration of the multisets (coins in non-increasing order) or sequences.
- Unordered, amount <= 3000: the logarithmic derivative of prod 1/(1 - x^c). With A = prod 1/(1 - x^c),
  x A'/A = sum_c c x^c / (1 - x^c), so n a_n = sum_{k=1}^n sigma(k) a_{n-k}, where sigma(k) is the sum of the
  denominations dividing k. Division by n mod the prime.
- Large amounts with a small denominator: the answer satisfies the linear recurrence given by the denominator of its
  generating function (prod (1 - x^c), degree sum(c), for unordered; 1 - sum x^c, degree max(c), for ordered), so
  a_n = sum_j r_j a_j with r(x) = x^n mod the reversed characteristic polynomial (Fiduccia's method: polynomial
  powering by repeated squaring), the first terms coming from the routes above.
- Limited supply: a DP that loops over every allowed multiplicity of each coin (no generating-function trick), when
  that costs at most 10^7 steps.
"""


def _brute(amount, coins, ordered, limits=None):
    coins = list(coins)
    lim = list(limits) if limits else [None] * len(coins)
    if ordered:
        memo = {}

        def seq(s):
            if s == 0:
                return 1
            if s in memo:
                return memo[s]
            memo[s] = sum(seq(s - c) for c in coins if c <= s)
            return memo[s]
        return seq(amount)

    def rec(i, s):
        if s == 0:
            return 1
        if i == len(coins):
            return 0
        c, m, tot, j = coins[i], lim[i], 0, 0
        while j * c <= s and (m is None or j <= m):
            tot += rec(i + 1, s - j * c)
            j += 1
        return tot
    return rec(0, amount)


def _logderiv(amount, coins, mod):
    sigma = [0] * (amount + 1)
    for c in coins:
        for k in range(c, amount + 1, c):
            sigma[k] += c
    a = [1] + [0] * amount
    for n in range(1, amount + 1):
        a[n] = sum(sigma[k] * a[n - k] for k in range(1, n + 1)) % mod * pow(n, mod - 2, mod) % mod
    return a


def _polymulmod(p, q, rec, mod):
    """p * q reduced modulo x^D - sum_i rec[i] x^(D-1-i)."""
    D = len(rec)
    prod = [0] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        if x:
            for j, y in enumerate(q):
                prod[i + j] = (prod[i + j] + x * y) % mod
    for k in range(len(prod) - 1, D - 1, -1):
        v = prod[k]
        if v:
            prod[k] = 0
            for i, r in enumerate(rec):           # x^k = sum rec[i] x^(k-1-i)
                prod[k - 1 - i] = (prod[k - 1 - i] + v * r) % mod
    return (prod + [0] * D)[:D]


def _fiduccia(n, denom, first, mod):
    """a_n for the series with sum_i denom[i] a_{m-i} = 0 (m >= D, denom[0] = 1), given a_0..a_{D-1} = first."""
    D = len(denom) - 1
    if n < D:
        return first[n] % mod
    rec = [(-denom[i]) % mod for i in range(1, D + 1)]     # a_m = sum rec[i-1] a_{m-i}
    result, base = [1] + [0] * (D - 1), ([0, 1] + [0] * (D - 2)) if D > 1 else [rec[0]]
    e = n
    while e:
        if e & 1:
            result = _polymulmod(result, base, rec, mod)
        base = _polymulmod(base, base, rec, mod)
        e >>= 1
    return sum(r * f for r, f in zip(result, first)) % mod


def _poly_from_factors(factors):
    out = [1]
    for f in factors:
        new = [0] * (len(out) + len(f) - 1)
        for i, x in enumerate(out):
            for j, y in enumerate(f):
                new[i + j] += x * y
        out = new
    return out


def ways_unordered(amount, coins, mod):
    if amount <= 60:
        return _brute(amount, coins, False) % mod
    if amount <= 3000:
        return _logderiv(amount, coins, mod)[amount]
    denom = _poly_from_factors([[1] + [0] * (c - 1) + [-1] for c in coins])
    D = len(denom) - 1
    first = _logderiv(D, coins, mod)[:D] if D <= 3000 else None
    return _fiduccia(amount, denom, first, mod)


def ways_ordered(amount, coins, mod):
    if amount <= 60:
        return _brute(amount, coins, True) % mod
    D = max(coins)
    denom = [1] + [0] * D
    for c in coins:
        denom[c] -= 1
    first = [_brute(s, coins, True) % mod for s in range(D)]
    return _fiduccia(amount, denom, first, mod)


def ways_limited(amount, coins, limits, mod):
    if amount <= 60:
        return _brute(amount, coins, False, limits) % mod
    a = [1] + [0] * amount
    for c, m in zip(coins, limits):
        top = min(m, amount // c)
        new = [0] * (amount + 1)
        for s in range(amount + 1):
            v = a[s]
            if v:
                for j in range(top + 1):
                    if s + j * c > amount:
                        break
                    new[s + j * c] += v
        a = [v % mod for v in new]
    return a[amount]


def covers(t):
    amount, coins = t["args"][0], t["args"][1]
    if amount <= 3000:
        return True
    if t["call"] == "ways_unordered":
        return sum(coins) <= 400
    if t["call"] == "ways_ordered":
        return max(coins) <= 60
    limits = t["args"][2]
    return sum(min(m, amount // c) + 1 for c, m in zip(coins, limits)) * amount <= 10 ** 7
