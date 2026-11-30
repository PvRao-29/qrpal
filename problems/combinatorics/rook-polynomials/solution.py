"""Permutations with forbidden positions, through rook numbers.

Rook numbers. r_k(B) = number of ways to put k rooks on cells of the board B with no two in a row or column. A row-
by-row DP with the set of used columns as state: each row either gets no rook or a rook on one of its cells in an
unused column. With at most 16 distinct columns the state is a 16-bit mask, and the DP tracks the number of rooks.

Inclusion-exclusion. Let A_c be the permutations that put the value of row i on a forbidden cell c = (i, j). A set of
forbidden cells can be hit simultaneously only if no two share a row or column, i.e. it is a placement of
non-attacking rooks; then (n - k)! permutations hit all k of them. So
    #avoiding = sum_k (-1)^k r_k (n - k)!.

Menage numbers (sigma(i) != i and sigma(i) != i + 1 mod n). The forbidden cells, as edges between row i and columns
i, i+1, form one cycle of length 2n, and non-attacking rooks are matchings in it. A k-matching of a 2n-cycle: choose
k of the 2n edges with no two adjacent, C(2n - k, k) * 2n / (2n - k) ways (cut the cycle at an edge: it is unused,
giving a path count C(2n - k - 1, k), or used, giving C(2n - k - 1, k - 1); add). So
    U_n = sum_k (-1)^k (2n / (2n - k)) C(2n - k, k) (n - k)!     (n >= 2; U_1 = 0).

Time O(rows 2^cols cols) for the rook numbers, O(n) big-integer terms for the sums; space O(2^cols n).
"""
import math


def rook_numbers(cells):
    cells = {(r, c) for r, c in cells}
    if not cells:
        return [1]
    cols = sorted({c for _, c in cells})
    cidx = {c: i for i, c in enumerate(cols)}
    rows = {}
    for r, c in cells:
        rows.setdefault(r, []).append(1 << cidx[c])
    dp = {0: [1]}                               # used-column mask -> counts by number of rooks
    for r in sorted(rows):
        nxt = {}
        for mask, cnt in dp.items():
            tgt = nxt.setdefault(mask, [0] * len(cnt))
            for k, v in enumerate(cnt):
                tgt[k] += v
            for bit in rows[r]:
                if not mask & bit:
                    t2 = nxt.setdefault(mask | bit, [])
                    if len(t2) < len(cnt) + 1:
                        t2.extend([0] * (len(cnt) + 1 - len(t2)))
                    for k, v in enumerate(cnt):
                        t2[k + 1] += v
        dp = nxt
    total = []
    for cnt in dp.values():
        if len(total) < len(cnt):
            total.extend([0] * (len(cnt) - len(total)))
        for k, v in enumerate(cnt):
            total[k] += v
    while len(total) > 1 and total[-1] == 0:
        total.pop()
    return total


def avoiding_permutations(n, cells):
    r = rook_numbers(cells)
    return sum((-1) ** k * rk * math.factorial(n - k) for k, rk in enumerate(r) if k <= n)


def menage(n):
    if n == 1:
        return 0
    total = 0
    for k in range(n + 1):
        rk = 2 * n * math.comb(2 * n - k, k) // (2 * n - k)
        total += (-1) ** k * rk * math.factorial(n - k)
    return total
