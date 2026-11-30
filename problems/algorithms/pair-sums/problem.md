---
title: Pairs That Net to a Target
difficulty: Easy
order: 3
minutes: 10
tags: hashing, two pointers
refs: MIT Quant Bible, §7.5 (counting pairs that sum to a given number); Bester, Interview Primer, question 26 (hash table versus sorting)
---
An internal crossing engine holds a list of signed order quantities in lots: positive to buy, negative to sell.
Two orders can be matched against each other when their quantities net to exactly `target` (with `target = 0`
they cancel completely). How many matchable pairs are there?

```
count_pairs(nums: list, target: int) -> int
```

Count the index pairs \(i < j\) with `nums[i] + nums[j] == target`. Pairs are pairs of **positions**: equal
quantities at different positions are different orders, and an order cannot be paired with itself. Expected
\(O(n)\) time.

### Example
```
count_pairs([3, -3, 5, -5, 3], 0) -> 3     # (3, -3) twice, because there are two 3s, and (5, -5)
count_pairs([4, 4, 4, 4], 8)      -> 6     # any two of the four
count_pairs([5, 1, 9], 10)        -> 1     # (1, 9); the single 5 cannot pair with itself
```

### Follow-up: sorted input, no extra memory
The book is already sorted ascending. Return the same count using \(O(1)\) extra space (no dictionary, no copy),
in \(O(n)\) time.

```
count_pairs_sorted(nums: list, target: int) -> int
```

```
count_pairs_sorted([-5, -3, 3, 3, 5], 0)     -> 3
count_pairs_sorted([1, 1, 2, 2, 3, 3], 4)    -> 5     # (1, 3) four ways, (2, 2) one way
```

### Constraints
- Up to 200,000 integers, each between \(-10^9\) and \(10^9\); `target` is an integer. Values repeat a lot.
- The count can be in the billions; Python integers handle that.
- Checking every pair is \(O(n^2)\) and will not finish on the large hidden books.

### What the interviewer is probing
- Do you replace the inner loop with a lookup: "how many earlier values equal `target - v`"?
- Do you count every pair exactly once, including when `v == target - v`?
- With sorted data: can you move two pointers inward and handle runs of equal values correctly?
