"""Pairs that net to a target.

One pass with a hash map of "how many times have I seen each value so far". When v arrives, every earlier
occurrence of target - v forms a pair with it, so add that count, then record v. Looking only backwards counts
each pair once, at its later index, and never pairs an element with itself.

Sorted input (follow-up): two pointers from the ends. Too small a sum moves the left pointer up, too large a
sum moves the right pointer down. On a hit, whole runs of equal values pair up at once: (run on the left) x
(run on the right) pairs, or m(m - 1)/2 if both pointers are inside one run of m equal values.

count_pairs: expected time O(n), extra space O(n).  count_pairs_sorted: time O(n), extra space O(1).
"""


def count_pairs(nums, target):
    seen = {}
    total = 0
    for v in nums:
        total += seen.get(target - v, 0)
        seen[v] = seen.get(v, 0) + 1
    return total


def count_pairs_sorted(nums, target):
    i, j = 0, len(nums) - 1
    total = 0
    while i < j:
        s = nums[i] + nums[j]
        if s < target:
            i += 1
        elif s > target:
            j -= 1
        elif nums[i] == nums[j]:                # everything from i to j is the same value
            m = j - i + 1
            total += m * (m - 1) // 2
            break
        else:
            a, b = nums[i], nums[j]
            left = right = 0
            while nums[i] == a:
                i += 1
                left += 1
            while nums[j] == b:
                j -= 1
                right += 1
            total += left * right
    return total
