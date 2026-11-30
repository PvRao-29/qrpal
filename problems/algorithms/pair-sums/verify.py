"""Independent oracle for pair-sums: brute force over every index pair i < j (no hashing, no two pointers).
Covers up to 3000 values."""


def count_pairs(nums, target):
    n = len(nums)
    return sum(1 for i in range(n) for j in range(i + 1, n) if nums[i] + nums[j] == target)


def count_pairs_sorted(nums, target):
    return count_pairs(nums, target)


def covers(t):
    return len(t["args"][0]) <= 3000
