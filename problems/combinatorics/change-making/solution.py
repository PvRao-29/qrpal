"""Ways to make change: the coefficient of x^amount in a product of generating functions.

Unordered (multisets of coins): each denomination c contributes 1 + x^c + x^{2c} + ... = 1 / (1 - x^c), so the
answer is [x^amount] prod_c 1 / (1 - x^c). Multiplying a series by 1 / (1 - x^c) is the in-place update
    a[s] += a[s - c]      for s = c, c + 1, ..., amount (ascending),
one pass per denomination. (Looping over coins outside and amounts inside is what makes it count multisets.)

Ordered (sequences): a sequence is a first coin followed by a sequence, so A(x) = 1 + P(x) A(x) with
P(x) = sum_c x^c, i.e. a[s] = sum_c a[s - c] with amounts outside and coins inside.

Limited supply (follow-up): coin c at most m times contributes 1 + x^c + ... + x^{mc} = (1 - x^{(m+1)c}) / (1 - x^c).
Multiply by the numerator (a[s] -= a[s - (m+1)c], descending s, so each a is the old value) and then divide by
1 - x^c (the ascending pass above): O(amount) per coin, whatever m is.

Everything mod `mod`. Time O(amount * number of coins), space O(amount).
"""


def ways_unordered(amount, coins, mod):
    a = [0] * (amount + 1)
    a[0] = 1
    for c in coins:
        for s in range(c, amount + 1):
            a[s] = (a[s] + a[s - c]) % mod
    return a[amount] % mod


def ways_ordered(amount, coins, mod):
    a = [0] * (amount + 1)
    a[0] = 1
    cs = sorted(coins)
    for s in range(1, amount + 1):
        tot = 0
        for c in cs:
            if c > s:
                break
            tot += a[s - c]
        a[s] = tot % mod
    return a[amount] % mod


def ways_limited(amount, coins, limits, mod):
    a = [0] * (amount + 1)
    a[0] = 1
    for c, m in zip(coins, limits):
        L = (m + 1) * c
        for s in range(amount, L - 1, -1):
            a[s] = (a[s] - a[s - L]) % mod
        for s in range(c, amount + 1):
            a[s] = (a[s] + a[s - c]) % mod
    return a[amount] % mod
