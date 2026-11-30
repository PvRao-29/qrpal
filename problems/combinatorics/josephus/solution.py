"""Josephus: re-number after every removal and recurse on the smaller circle.

Work 0-indexed, counting from position 0. The first removal is position (k - 1) mod n. Re-number the remaining
n - 1 people starting from the one after the removed person: old position = (new position + k) mod n. Hence
    J(1) = 0,    J(n) = (J(n - 1) + k) mod n,
and the survivor's label is J(n) + 1. The same shift gives the m-th person removed: if E(s, j) is the 0-indexed
position of the j-th removal in a circle of s, then E(s, 1) = (k - 1) mod s and E(s, j) = (E(s - 1, j - 1) + k) mod s,
so start from the circle of size n - m + 1, where the m-th removal is the first one, and climb back to n.

k = 2 has a closed form. Each full pass around a circle of even size 2m removes every second person and returns to
the start with m people at odd labels: J(2m) = 2 J(m) - 1 (1-indexed), J(2m + 1) = 2 J(m) + 1. Writing
n = 2^a + l with 0 <= l < 2^a, the survivor is 2 l + 1 (move the leading binary digit of n to the end).

Time O(n) (or O(m)) for general k, O(1) big-integer operations for k = 2; space O(1).
"""


def survivor(n, k):
    if k == 2:
        top = 1 << (n.bit_length() - 1)
        return 2 * (n - top) + 1
    j = 0
    for s in range(2, n + 1):
        j = (j + k) % s
    return j + 1


def kth_eliminated(n, k, m):
    s = n - m + 1
    e = (k - 1) % s
    for size in range(s + 1, n + 1):
        e = (e + k) % size
    return e + 1
