"""Sums over subsets (the zeta transform on the Boolean lattice) and its inverse.

g[mask] = sum_{sub subset of mask} f[sub]. Doing it one bit at a time: after processing bits 0..i-1, h[mask] holds the
sum over sub that agree with mask on bits i..b-1 and are below it on bits 0..i-1. Processing bit i adds, for every
mask with bit i set, the value at mask without bit i. After all b bits, h = g. O(b 2^b) instead of O(3^b).
The inverse (Mobius) subtracts instead of adding, bit by bit: f[mask] = sum_{sub} (-1)^{|mask - sub|} g[sub].

Disjoint pairs: nums[i] & nums[j] == 0 iff nums[j] is a subset of the complement of nums[i]. With cnt[v] the number
of occurrences of v, the zeta transform gives, for every mask, the number of nums that are subsets of it. Then
ordered pairs (i, j), i != j, number sum_i sub[~nums[i]] minus the pairs i = j (only nums[i] = 0 is disjoint from
itself); halve for unordered pairs.

Follow-up, subsets whose OR is the full mask: with c(T) = number of nums that are subsets of T, the non-empty
subsets of nums whose OR lies inside T number 2^c(T) - 1; inclusion-exclusion over the missing bits gives
    sum_{T} (-1)^{b - |T|} (2^c(T) - 1)  (mod p).

Time O(b 2^b + N), space O(2^b).
"""


def subset_sums(f):
    g = list(f)
    n = len(g)
    bit = 1
    while bit < n:
        for mask in range(n):
            if mask & bit:
                g[mask] += g[mask ^ bit]
        bit <<= 1
    return g


def mobius(g):
    f = list(g)
    n = len(f)
    bit = 1
    while bit < n:
        for mask in range(n):
            if mask & bit:
                f[mask] -= f[mask ^ bit]
        bit <<= 1
    return f


def _subset_counts(nums, bits):
    cnt = [0] * (1 << bits)
    for v in nums:
        cnt[v] += 1
    return subset_sums(cnt)


def count_disjoint_pairs(nums, bits):
    full = (1 << bits) - 1
    sub = _subset_counts(nums, bits)
    ordered = sum(sub[full ^ v] for v in nums) - sum(1 for v in nums if v == 0)
    return ordered // 2


def subsets_covering(nums, bits, mod):
    full = (1 << bits) - 1
    sub = _subset_counts(nums, bits)
    total = 0
    for T in range(full + 1):
        term = (pow(2, sub[T], mod) - 1) % mod
        if (bits - bin(T).count("1")) % 2:
            total -= term
        else:
            total += term
    return total % mod
