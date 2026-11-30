"""Independent oracle for ticket-line: count the good orders with a DP over (fives so far, tens so far), exact
integers, divided by C(n + m, n). No reflection. Covers sizes up to 600 (the closed form is what scales).
- no stall: a ten may only come when more fives than tens have been served before it (weak inequality);
- always ahead: after every ballot, A's count is strictly above B's.
"""
from fractions import Fraction as F
from math import comb


def _count(x, y, ok):
    ways = [[0] * (y + 1) for _ in range(x + 1)]
    ways[0][0] = 1
    for i in range(x + 1):
        for j in range(y + 1):
            if (i, j) == (0, 0):
                continue
            if not ok(i, j):
                continue
            ways[i][j] = (ways[i - 1][j] if i else 0) + (ways[i][j - 1] if j else 0)
    return ways[x][y]


def prob_no_stall(n, m):
    if n + m == 0:
        return 1.0
    return float(F(_count(n, m, lambda i, j: j <= i), comb(n + m, n)))


def prob_always_ahead(a, b):
    return float(F(_count(a, b, lambda i, j: i > j), comb(a + b, a)))


def covers(t):
    return max(t["args"]) <= 600


def check(ref):
    """Brute force over all orders for tiny queues."""
    from itertools import permutations
    fails = []
    for n, m in [(3, 2), (3, 3), (4, 2)]:
        orders = set(permutations([5] * n + [10] * m))
        good = 0
        for o in orders:
            till, fine = 0, True
            for x in o:
                if x == 5:
                    till += 1
                elif till:
                    till -= 1
                else:
                    fine = False
                    break
            good += fine
        if abs(ref["prob_no_stall"](n, m) - good / len(orders)) > 1e-12:
            fails.append(f"prob_no_stall({n}, {m}) disagrees with enumeration")
    return fails
