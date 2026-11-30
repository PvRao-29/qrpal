"""Counting without listing.

choose(n, k): build the answer one factor at a time,

    C(m + i, i) = C(m + i - 1, i - 1) * (m + i) / i      with m = n - k,

so every intermediate value is itself a binomial coefficient and the division is exact. Using the smaller of
k and n - k keeps the loop short. No factorials: n! is astronomically larger than the answer.

arrangements(counts): place the letters one kind at a time. With `total` positions used so far (including the
c copies being placed), there are C(total, c) ways to choose which of them hold the new letter. The product is the
multinomial coefficient (sum counts)! / prod(counts!).

count_sums(total, parts, positive): stars and bars. A non-negative solution is a row of `total` stars and
`parts - 1` bars, so there are C(total + parts - 1, parts - 1). For positive parts hand each part one unit first.

Time O(min(k, n - k)) big-integer multiplications per binomial coefficient, space O(1).
"""


def choose(n: int, k: int) -> int:
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)
    m = n - k
    c = 1
    for i in range(1, k + 1):
        c = c * (m + i) // i
    return c


def arrangements(counts: list) -> int:
    total, ways = 0, 1
    for c in counts:
        total += c
        ways *= choose(total, c)
    return ways


def count_sums(total: int, parts: int, positive: bool) -> int:
    if positive:
        total -= parts
    if total < 0:
        return 0
    return choose(total + parts - 1, parts - 1)
