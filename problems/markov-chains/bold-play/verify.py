"""Independent oracle for bold-play: enumerate the fortunes bold play can reach, write a first-step equation for
each, and solve the system exactly in fractions. No binary-digit reading and no cycle-closing shortcut.

Fortunes are integers j out of a goal n (for Part 1, x = k / 2^m means n = 2^m). From 0 < j < n bold play stakes
s = min(j, n - j): j -> j + s with probability p, j -> j - s otherwise; 0 and n absorb. Covers runs with at most
400 reachable fortunes. Timid play solves its own (tridiagonal) gambler's-ruin system exactly.
"""
from fractions import Fraction as F


def _bold(k, n, p):
    p = F(p)
    if k <= 0:
        return F(0)
    if k >= n:
        return F(1)
    reach, todo = {k}, [k]
    while todo:
        j = todo.pop()
        s = min(j, n - j)
        for t in (j + s, j - s):
            if 0 < t < n and t not in reach:
                reach.add(t)
                todo.append(t)
                if len(reach) > 400:
                    raise ValueError("too many states")
    states = sorted(reach)
    idx = {j: i for i, j in enumerate(states)}
    m = len(states)
    A = [[F(0)] * (m + 1) for _ in range(m)]
    for j in states:
        i, s = idx[j], min(j, n - j)
        A[i][i] += 1
        for t, w in ((j + s, p), (j - s, 1 - p)):
            if t == n:
                A[i][m] += w
            elif t > 0:
                A[i][idx[t]] -= w
    for c in range(m):
        piv = next(r for r in range(c, m) if A[r][c] != 0)
        A[c], A[piv] = A[piv], A[c]
        inv = 1 / A[c][c]
        A[c] = [x * inv for x in A[c]]
        for r in range(m):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    return A[idx[k]][m]


def bold_play_success(x, p):
    fr = F(x)
    return float(_bold(fr.numerator, fr.denominator, p))


def bold_play_units(k, n, p):
    return float(_bold(k, n, p))


def _timid(k, n, p):
    p = F(p)
    if k <= 0:
        return F(0)
    if k >= n:
        return F(1)
    m, q = n - 1, 1 - p
    diag, upper, rhs, lower = [F(1)] * m, [-p] * m, [F(0)] * m, [-q] * m
    rhs[-1] += p
    for i in range(1, m):
        w = lower[i] / diag[i - 1]
        diag[i] -= w * upper[i - 1]
        rhs[i] -= w * rhs[i - 1]
    x = [F(0)] * m
    x[-1] = rhs[-1] / diag[-1]
    for i in range(m - 2, -1, -1):
        x[i] = (rhs[i] - upper[i] * x[i + 1]) / diag[i]
    return x[k - 1]


def timid_play_success(k, n, p):
    return float(_timid(k, n, p))


def bold_beats_timid(k, n, p):
    return _bold(k, n, p) > (1 + F(1, 10 ** 9)) * _timid(k, n, p)


def covers(t):
    try:
        args = t["args"]
        if t["call"] == "bold_play_success":
            fr = F(args[0])
            return fr.denominator <= 2 ** 60 and _count(fr.numerator, fr.denominator) <= 400
        if t["call"] in ("bold_play_units", "bold_beats_timid"):
            return _count(args[0], args[1]) <= 400
        return True
    except ValueError:
        return False


def _count(k, n):
    if k <= 0 or k >= n:
        return 0
    reach, todo = {k}, [k]
    while todo and len(reach) <= 400:
        j = todo.pop()
        s = min(j, n - j)
        for t in (j + s, j - s):
            if 0 < t < n and t not in reach:
                reach.add(t)
                todo.append(t)
    return len(reach)
