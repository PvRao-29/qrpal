"""Independent oracle for barrier paths: counting tables, no reflection.

- a + b <= 16: brute force over the positions of the up-steps, checking every visited point.
- paths_avoiding: the grid table paths[x][y] = paths[x-1][y] + paths[x][y-1], with cells on the line y = x + t set
  to 0, for a * b <= 4 * 10^6 (exact integers, reduced mod p at the end).
- paths_in_band: the walk d = y - x as a vector of counts over the allowed levels -s+1 .. t-1, advanced one step at a
  time, for (a + b) * (s + t) <= 2 * 10^7. The endpoint d = b - a then fixes the number of each step.
"""
import itertools


def _brute(a, b, ok):
    n, good = a + b, 0
    for ups in itertools.combinations(range(n), b):
        u, x, y, fine = set(ups), 0, 0, ok(0)
        for i in range(n):
            if i in u:
                y += 1
            else:
                x += 1
            if not ok(y - x):
                fine = False
                break
        good += fine
    return good


def paths_avoiding(a, b, t, mod):
    if a + b <= 16:
        return _brute(a, b, lambda d: d != t) % mod
    row = [1] * (a + 1)                 # y = 0 is below the line y = x + t for every x >= 0
    for y in range(1, b + 1):
        new = [0] * (a + 1)
        for x in range(a + 1):
            if y == x + t:
                continue
            new[x] = (row[x] + (new[x - 1] if x else 0)) % mod
        row = new
    return row[a] % mod


def paths_in_band(a, b, s, t, mod):
    if a + b <= 16:
        return _brute(a, b, lambda d: -s < d < t) % mod
    lo, hi = -s + 1, t - 1
    width = hi - lo + 1
    vec = [0] * width
    vec[-lo] = 1
    for _ in range(a + b):
        vec = [((vec[i - 1] if i else 0) + (vec[i + 1] if i + 1 < width else 0)) % mod for i in range(width)]
    e = b - a
    return vec[e - lo] if lo <= e <= hi else 0


def covers(t):
    a, b = t["args"][0], t["args"][1]
    if t["call"] == "paths_avoiding":
        return a + b <= 16 or a * b <= 4 * 10 ** 6
    s, tt = t["args"][2], t["args"][3]
    return a + b <= 16 or (a + b) * (s + tt) <= 2 * 10 ** 7
