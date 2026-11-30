"""Independent oracle for forbidden positions: no inclusion-exclusion, no closed forms.

- rook_numbers: deletion-contraction on the set of cells, R(B) = R(B - c) + x R(B minus the row and column of c),
  memoised on frozensets, for up to 64 cells; brute force over subsets for up to 16 cells.
- avoiding_permutations: direct counting. Only the rows that contain forbidden cells are constrained. Assign those rows
  one at a time, either to an allowed column among the board's columns (tracked in a bitmask) or to one of the other
  n - |columns| columns (only how many are used matters); the remaining n - |rows| rows then fill the remaining columns
  in (n - |rows|)! ways. For n <= 9, every permutation is also checked by brute force.
- menage: n <= 9 by brute force over permutations; n <= 16 by the same direct DP with the full cyclic board;
  beyond that, the rook numbers of the board are counted as k-matchings of a 2n-cycle by a transfer DP along the
  cycle (state: first and current edge used or not), n <= 300, then combined with (n - k)! by inclusion-exclusion.
"""
import itertools
import math
from functools import lru_cache


def _brute_rooks(cells):
    out = [0] * (len(cells) + 1)
    for k in range(len(cells) + 1):
        for combo in itertools.combinations(cells, k):
            if len({r for r, _ in combo}) == k and len({c for _, c in combo}) == k:
                out[k] += 1
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return out


@lru_cache(maxsize=None)
def _dc(cells):
    if not cells:
        return (1,)
    c = min(cells)
    a = _dc(cells - {c})
    b = _dc(frozenset(x for x in cells if x[0] != c[0] and x[1] != c[1]))
    n = max(len(a), len(b) + 1)
    out = [0] * n
    for k, v in enumerate(a):
        out[k] += v
    for k, v in enumerate(b):
        out[k + 1] += v
    return tuple(out)


def rook_numbers(cells):
    cs = sorted({(r, c) for r, c in cells})
    if len(cs) <= 16:
        return _brute_rooks(cs)
    return list(_dc(frozenset(cs)))


def _direct(n, cells):
    cells = {(r, c) for r, c in cells}
    cols = sorted({c for _, c in cells})
    rows = sorted({r for r, _ in cells})
    cid = {c: i for i, c in enumerate(cols)}
    other = n - len(cols)
    dp = {0: 1}                                  # mask of board columns used -> ways (other used = rows done - popcount)
    for step, r in enumerate(rows):
        nxt = {}
        for mask, w in dp.items():
            used_other = step - bin(mask).count("1")
            if other - used_other > 0:
                nxt[mask] = nxt.get(mask, 0) + w * (other - used_other)
            for c in cols:
                b = 1 << cid[c]
                if not mask & b and (r, c) not in cells:
                    nxt[mask | b] = nxt.get(mask | b, 0) + w
        dp = nxt
    return sum(dp.values()) * math.factorial(n - len(rows))


def avoiding_permutations(n, cells):
    if n <= 9:
        bad = {(r, c) for r, c in cells}
        return sum(1 for p in itertools.permutations(range(n)) if all((i, p[i]) not in bad for i in range(n)))
    return _direct(n, cells)


def menage(n):
    if n <= 9:
        return sum(1 for p in itertools.permutations(range(n))
                   if all(p[i] != i and p[i] != (i + 1) % n for i in range(n)))
    if n <= 16:
        return _direct(n, [(i, i) for i in range(n)] + [(i, (i + 1) % n) for i in range(n)])
    m = 2 * n                                   # edges e_0..e_{m-1} of a cycle; e_i adjacent to e_{i+1}
    # dp[(first_used, last_used)] = list of counts by number of chosen edges
    dp = {(False, False): [1, 0], (True, True): [0, 1]}
    for _ in range(1, m):
        nxt = {}
        for (f, l), cnt in dp.items():
            a = nxt.setdefault((f, False), [0] * (len(cnt) + 1))
            for k, v in enumerate(cnt):
                a[k] += v
            if not l:
                b = nxt.setdefault((f, True), [0] * (len(cnt) + 1))
                for k, v in enumerate(cnt):
                    b[k + 1] += v
        dp = nxt
    r = [0] * (m + 2)
    for (f, l), cnt in dp.items():
        if f and l:
            continue                             # first and last edges are adjacent on the cycle
        for k, v in enumerate(cnt):
            r[k] += v
    return sum((-1) ** k * r[k] * math.factorial(n - k) for k in range(n + 1))


def covers(t):
    if t["call"] == "rook_numbers":
        return len({tuple(c) for c in t["args"][0]}) <= 64
    if t["call"] == "menage":
        return t["args"][0] <= 300
    return True
