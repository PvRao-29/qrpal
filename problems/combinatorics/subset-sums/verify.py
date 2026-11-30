"""Independent oracle for sums over subsets.

- subset_sums / mobius, b <= 12: the definition, enumerating the submasks of every mask with sub = (sub - 1) & mask
  (3^b steps); the inverse by its inclusion-exclusion formula with signs (-1)^{|mask| - |sub|}. For b > 12 the
  Kronecker (Yates) recursion: the transform of [L, H] (low and high halves by the top bit) is [T(L), T(L) + T(H)], and
  the inverse is [T^-1(L), T^-1(H) - T^-1(L)], applied recursively.
- count_disjoint_pairs: every pair checked for N <= 2000; otherwise the distinct values are tallied and every pair of
  distinct values checked (at most 1100 distinct values); with more, subset counts from the recursive transform.
- subsets_covering: brute force over all subsets of the items for N <= 14; otherwise inclusion-exclusion with each
  c(T) counted by scanning the items (O(N 2^b), for N 2^b <= 4 * 10^6), or from the recursive transform beyond.
"""


def _zeta_rec(f, sign):
    n = len(f)
    if n == 1:
        return list(f)
    half = n // 2
    L, H = _zeta_rec(f[:half], sign), _zeta_rec(f[half:], sign)
    return L + [h + sign * l for l, h in zip(L, H)]


def subset_sums(f):
    n = len(f)
    if n <= 1 << 12:
        g = []
        for mask in range(n):
            s, sub = 0, mask
            while True:
                s += f[sub]
                if sub == 0:
                    break
                sub = (sub - 1) & mask
            g.append(s)
        return g
    return _zeta_rec(f, 1)


def mobius(g):
    n = len(g)
    if n <= 1 << 12:
        f = []
        for mask in range(n):
            s, sub, pm = 0, mask, bin(mask).count("1")
            while True:
                s += g[sub] * (-1) ** (pm - bin(sub).count("1"))
                if sub == 0:
                    break
                sub = (sub - 1) & mask
            f.append(s)
        return f
    return _zeta_rec(g, -1)


def count_disjoint_pairs(nums, bits):
    n = len(nums)
    if n <= 2000:
        return sum(1 for i in range(n) for j in range(i + 1, n) if nums[i] & nums[j] == 0)
    tally = {}
    for v in nums:
        tally[v] = tally.get(v, 0) + 1
    if len(tally) > 1100:
        # many distinct values: count, for each value, the items inside its complement with the recursive transform
        cnt = [0] * (1 << bits)
        for v, c in tally.items():
            cnt[v] = c
        sub = _zeta_rec(cnt, 1)
        full = (1 << bits) - 1
        return (sum(c * sub[full ^ v] for v, c in tally.items()) - tally.get(0, 0)) // 2
    vals = list(tally)
    total = 0
    for i, a in enumerate(vals):
        if a == 0:
            total += tally[a] * (tally[a] - 1) // 2
        for b in vals[i + 1:]:
            if a & b == 0:
                total += tally[a] * tally[b]
    return total


def subsets_covering(nums, bits, mod):
    full = (1 << bits) - 1
    n = len(nums)
    if n <= 14:
        cnt = 0
        for s in range(1, 1 << n):
            o = 0
            for i in range(n):
                if s >> i & 1:
                    o |= nums[i]
            cnt += o == full
        return cnt % mod
    if n * (1 << bits) > 4 * 10 ** 6:
        cnt = [0] * (1 << bits)
        for v in nums:
            cnt[v] += 1
        sub = _zeta_rec(cnt, 1)
    else:
        sub = None
    total = 0
    for T in range(full + 1):
        c = sub[T] if sub else sum(1 for v in nums if v & T == v)
        term = pow(2, c, mod) - 1
        total += -term if (bits - bin(T).count("1")) % 2 else term
    return total % mod

