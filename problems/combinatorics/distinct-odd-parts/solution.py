"""Partition counts through Euler's product identities.

p(n): P(x) = sum p(n) x^n = prod_{k>=1} 1 / (1 - x^k). Euler's pentagonal number theorem says
prod (1 - x^k) = sum_{j in Z} (-1)^j x^{j(3j-1)/2}, and P(x) times that product is 1, so
    p(n) = sum_{j != 0} (-1)^{j+1} p(n - g_j),     g_j = j(3j - 1)/2  (1, 2, 5, 7, 12, 15, ...),
about 2 sqrt(2n/3) terms per n: O(n^1.5) in all.

Distinct parts: Q(x) = prod (1 + x^k) = prod (1 - x^{2k}) / (1 - x^k) = P(x) * E(x^2), where E is the pentagonal
series. So q(n) = sum_j (-1)^j p(n - 2 g_j), again O(sqrt n) terms once p is known.

Odd parts: prod (1 - x^{2k}) / (1 - x^k) also equals prod over odd m of 1 / (1 - x^m) (the even factors cancel),
which is the generating function of partitions into odd parts. Euler's identity: odd_parts(n) = q(n).

Exactly k distinct parts (follow-up): subtract k-1, k-2, ..., 0 from the parts in decreasing order (the staircase);
what remains is a partition of n - k(k+1)/2 into at most k parts, counted by the DP
    f(m, j) = f(m, j - 1) + f(m - j, j)      (at most j parts = at most j - 1 parts, or exactly j: remove a column).

Time O(n^1.5) for p, q and the odd count, O((n - k(k+1)/2) k) for the follow-up; space O(n).
"""


def _pentagonals(n):
    out, j = [], 1
    while True:
        a, b = j * (3 * j - 1) // 2, j * (3 * j + 1) // 2      # g_j and g_{-j}
        if a > n:
            break
        out.append((a, j))
        if b <= n:
            out.append((b, j))
        j += 1
    return out


def _p_table(n):
    p = [1] + [0] * n
    pent = _pentagonals(n)
    for m in range(1, n + 1):
        s = 0
        for g, j in pent:
            if g > m:
                break
            s += p[m - g] if j % 2 else -p[m - g]
        p[m] = s
    return p


def partitions(n):
    return _p_table(n)[n]


def distinct_parts(n):
    p = _p_table(n)
    total = p[n]
    for g, j in _pentagonals(n // 2):
        if 2 * g <= n:
            total += -p[n - 2 * g] if j % 2 else p[n - 2 * g]
    return total


def odd_parts(n):
    return distinct_parts(n)


def distinct_parts_k(n, k):
    if k == 0:
        return 1 if n == 0 else 0
    m = n - k * (k + 1) // 2
    if m < 0:
        return 0
    f = [1] + [0] * m                 # at most 0 parts
    for j in range(1, k + 1):
        for s in range(j, m + 1):
            f[s] += f[s - j]
    return f[m]
