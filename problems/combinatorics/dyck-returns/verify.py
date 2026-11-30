"""Independent oracle for mountain ranges.

- n <= 11: every range is generated (recursively, one step at a time) and its returns and peaks are counted.
- mountains, n > 11: the convolution recursion C_{m+1} = sum_i C_i C_{m-i} (first-return decomposition) for
  n <= 400; beyond that the reflection count C(2n, n) - C(2n, n+1).
- returns, n > 11: a range with k returns is k primitive pieces, a primitive piece of size m being U (range of size
  m - 1) D, so the count is the coefficient of x^n in (x C(x))^k, computed by k polynomial multiplications for
  n <= 150. Beyond that: the paths left after deleting the returning D's are strictly positive paths from 0 to k of
  length 2n - k, counted by reflection as C(2n-k-1, n-1) - C(2n-k-1, n).
- peaks, n > 11: a dynamic programme over (height, last step was U, peaks so far) for n <= 60; beyond that the
  2x2 determinant C(n-1, k-1)^2 - C(n-1, k) C(n-1, k-2) for dominated pairs of run-end sets.
check(): the returns and the peaks each sum to C_n over k, and the peak counts are symmetric in k <-> n + 1 - k.
"""
import math


def _enumerate(n):
    out = {}                                # (returns, peaks) -> count

    def rec(u, d, h, last_up, ret, pk):
        if u == n and d == n:
            out[(ret, pk)] = out.get((ret, pk), 0) + 1
            return
        if u < n:
            rec(u + 1, d, h + 1, True, ret, pk)
        if d < u:
            rec(u, d + 1, h - 1, False, ret + (h == 1), pk + last_up)
    rec(0, 0, 0, False, 0, 0)
    return out


def _cmb(n, k):
    return math.comb(n, k) if 0 <= k <= n else 0


def mountains(n):
    if n <= 11:
        return sum(_enumerate(n).values())
    if n <= 400:
        c = [1]
        for m in range(n):
            c.append(sum(c[i] * c[m - i] for i in range(m + 1)))
        return c[n]
    return math.comb(2 * n, n) - math.comb(2 * n, n + 1)


def mountains_with_returns(n, k):
    if n <= 11:
        return sum(v for (r, p), v in _enumerate(n).items() if r == k)
    if k < 1 or k > n:
        return 0
    if n <= 150:
        cat = [1]
        for m in range(n):
            cat.append(sum(cat[i] * cat[m - i] for i in range(m + 1)))
        prim = [0] + cat[:n]                # x C(x): primitive pieces of size m >= 1
        poly = [1] + [0] * n
        for _ in range(k):
            new = [0] * (n + 1)
            for i, a in enumerate(poly):
                if a:
                    for j in range(1, n + 1 - i):
                        new[i + j] += a * prim[j]
            poly = new
        return poly[n]
    m = 2 * n - k
    return _cmb(m - 1, n - 1) - _cmb(m - 1, n)


def mountains_with_peaks(n, k):
    if n <= 11:
        return sum(v for (r, p), v in _enumerate(n).items() if p == k)
    if k < 1 or k > n:
        return 0
    if n <= 60:
        # state: (ups used, height, last was U) -> list of counts by peaks
        dp = {(0, 0, False): {0: 1}}
        for _ in range(2 * n):
            nxt = {}
            for (u, h, lu), cnt in dp.items():
                d = u - h
                moves = []
                if u < n:
                    moves.append(((u + 1, h + 1, True), 0))
                if h > 0 and d < n:
                    moves.append(((u, h - 1, False), 1 if lu else 0))
                for key, inc in moves:
                    tgt = nxt.setdefault(key, {})
                    for pk, v in cnt.items():
                        tgt[pk + inc] = tgt.get(pk + inc, 0) + v
            dp = nxt
        return dp.get((n, 0, False), {}).get(k, 0)
    return _cmb(n - 1, k - 1) ** 2 - _cmb(n - 1, k) * _cmb(n - 1, k - 2)


def check(ref):
    fails = []
    for n in (1, 2, 7, 30, 200):
        c = ref["mountains"](n)
        if sum(ref["mountains_with_returns"](n, k) for k in range(n + 2)) != c:
            fails.append(f"returns do not sum to the Catalan number at n = {n}")
        if sum(ref["mountains_with_peaks"](n, k) for k in range(n + 2)) != c:
            fails.append(f"peaks do not sum to the Catalan number at n = {n}")
        for k in range(1, n + 1):
            if ref["mountains_with_peaks"](n, k) != ref["mountains_with_peaks"](n, n + 1 - k):
                fails.append(f"peak counts not symmetric at n = {n}, k = {k}")
                break
    return fails
