"""Independent oracle for partition counts: knapsack tables and a recursion on the number of parts, no pentagonal
numbers and no use of Euler's identity.

- n <= 30: every partition is generated (parts in non-increasing order) and checked directly.
- partitions, n <= 3000: the table over parts 1..n (each part used any number of times).
- odd_parts, n <= 3000: the same table restricted to odd parts (the n = 9999 test is beyond it and skipped).
- distinct_parts, any n <= 10^4: q(n) = sum_k q(n, k), with q(n, k) = q(n - k, k) + q(n - k, k - 1) (remove one from
  every part; the smallest part was 1 or not), k up to sqrt(2n): O(n^1.5).
- distinct_parts_k: the same q(n, k) recursion.
check(): Euler's identity (odd = distinct) on the reference for n up to 300, and p(n) = sum_k p(n, exactly k parts)
by the column recursion for n <= 120.
"""


def _all_partitions(n, max_part=None, distinct=False, odd=False):
    if max_part is None:
        max_part = n
    if n == 0:
        return 1
    tot = 0
    for part in range(min(n, max_part), 0, -1):
        if odd and part % 2 == 0:
            continue
        tot += _all_partitions(n - part, part - 1 if distinct else part, distinct, odd)
    return tot


def _table(n, parts, once=False):
    a = [1] + [0] * n
    for c in parts:
        rng = range(n, c - 1, -1) if once else range(c, n + 1)
        for s in rng:
            a[s] += a[s - c]
    return a[n]


def _q_by_parts(n):
    """q[k][m] for all m <= n and k up to the largest possible number of distinct parts."""
    kmax = 0
    while (kmax + 1) * (kmax + 2) // 2 <= n:
        kmax += 1
    q = [[1] + [0] * n]                       # zero parts
    for k in range(1, kmax + 1):
        row = [0] * (n + 1)
        prev = q[k - 1]
        for m in range(k * (k + 1) // 2, n + 1):
            row[m] = row[m - k] + prev[m - k]
        q.append(row)
    return q


def partitions(n):
    if n <= 30:
        return _all_partitions(n)
    return _table(n, range(1, n + 1))


def odd_parts(n):
    if n <= 30:
        return _all_partitions(n, odd=True)
    return _table(n, range(1, n + 1, 2))


def distinct_parts(n):
    if n <= 30:
        return _all_partitions(n, distinct=True)
    return sum(row[n] for row in _q_by_parts(n))


def distinct_parts_k(n, k):
    if n <= 30:
        def rec(m, maxp, left):
            if left == 0:
                return 1 if m == 0 else 0
            return sum(rec(m - p, p - 1, left - 1) for p in range(min(m, maxp), 0, -1))
        return rec(n, n, k)
    q = _q_by_parts(n)
    return q[k][n] if k < len(q) else 0


def covers(t):
    return t["call"] not in ("partitions", "odd_parts") or t["args"][0] <= 3000


def check(ref):
    fails = []
    for n in range(0, 301):
        if ref["odd_parts"](n) != ref["distinct_parts"](n):
            fails.append(f"odd_parts({n}) != distinct_parts({n})")
            break
    for n in range(1, 121):
        # p(n) = sum_k P(n, k), P(n, k) = P(n - 1, k - 1) + P(n - k, k) (a part equal to 1, or subtract 1 from all)
        P = [[0] * (n + 1) for _ in range(n + 1)]
        P[0][0] = 1
        for m in range(1, n + 1):
            for k in range(1, m + 1):
                P[m][k] = P[m - 1][k - 1] + (P[m - k][k] if m - k >= k else 0)
        if sum(P[n]) != ref["partitions"](n):
            fails.append(f"partitions({n}) disagrees with the parts-count recursion")
            break
    return fails
