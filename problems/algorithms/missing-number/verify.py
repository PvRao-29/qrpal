"""Independent oracle for the dropped packet: set difference against 1..n (O(n) memory, which the problem forbids
for the learner but is the plainest possible check)."""


def missing(nums, n):
    return (set(range(1, n + 1)) - set(nums)).pop()


def two_missing(nums, n):
    return sorted(set(range(1, n + 1)) - set(nums))
