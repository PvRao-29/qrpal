"""The dropped packet.

The numbers 1..n sum to n(n + 1)/2. Whatever is absent from that total is the missing number:

    missing = n(n + 1)/2 - sum(nums)

Two missing numbers a < b: the same subtraction gives s = a + b. Because a != b, a <= s // 2 < b, so exactly
one of them lies in 1..p with p = s // 2. Apply the one-missing trick to that half: a = p(p + 1)/2 minus the
sum of the values that are <= p, and b = s - a.

Time O(n), extra space O(1) (one or two running totals; no set, no sort, no copy).
"""


def missing(nums, n):
    return n * (n + 1) // 2 - sum(nums)


def two_missing(nums, n):
    s = n * (n + 1) // 2 - sum(nums)            # a + b
    p = s // 2                                  # a <= p < b
    a = p * (p + 1) // 2 - sum(v for v in nums if v <= p)
    return [a, s - a]
