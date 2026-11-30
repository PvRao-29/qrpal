---
title: Sums Over Subsets
difficulty: Medium
order: 19
minutes: 25
tags: bitmask dp, inclusion-exclusion, subset sums
---
Index the subsets of a \(b\)-element set by bitmasks \(0, \dots, 2^b - 1\) (bit \(i\) set means element \(i\) is in). Many counting
questions about "which features does each item have" come down to one transform: for every mask, add up a value
over all of its submasks.

```
subset_sums(f: list) -> list    # g[mask] = sum of f[sub] over every sub with sub & mask == sub
mobius(g: list) -> list         # the inverse: recover f from g
```

`f` has length \(2^b\). The naive double loop over (mask, submask) costs \(3^b\) steps; do better.

Then use it. Each of the `nums` is a bitmask below \(2^{\text{bits}}\) (the set of features an item has). Count the unordered
pairs of items (different positions \(i < j\)) that share **no** feature: `nums[i] & nums[j] == 0`.

```
count_disjoint_pairs(nums: list, bits: int) -> int
```

### Example
```
subset_sums([1, 2, 3, 4])                  -> [1, 3, 4, 10]
mobius([1, 3, 4, 10])                      -> [1, 2, 3, 4]
count_disjoint_pairs([1, 2, 3, 0], 2)      -> 4      # (1,2), (1,0), (2,0), (3,0)
count_disjoint_pairs([0, 0, 0], 3)         -> 3      # the empty mask is disjoint from everything, itself included
```

### Follow-up: covering every feature
Count the non-empty subsets of the items (by position, so equal masks at different positions are different items)
whose OR is the full mask \(2^{\text{bits}} - 1\), modulo the prime `mod`.

```
subsets_covering(nums: list, bits: int, mod: int) -> int
```

```
subsets_covering([1, 2, 3], 2, 10**9 + 7)   -> 5     # {3}, {1,2}, {1,3}, {2,3}, {1,2,3}
```

### Constraints
- `subset_sums`, `mobius`: \(0 \le b \le 16\), integer entries with \(|f_i| \le 10^9\) (results are exact integers).
- `count_disjoint_pairs`, `subsets_covering`: \(1 \le\) `bits` \(\le 16\), up to \(10^5\) items. Checking all pairs is \(5 \cdot 10^9\)
  steps: too slow. `mod` is a prime.
- The whole test run has 20 seconds; \(b \cdot 2^b\) at \(b = 16\) is about \(10^6\) steps, fine in Python.

### What the interviewer is probing
- Can you organise the sum over submasks one bit at a time, and say what the table holds after each bit?
- Do you see the inverse transform (inclusion-exclusion over the missing bits) as the same loop with a minus sign?
- Can you translate "disjoint" and "covers everything" into subset counts and inclusion-exclusion?
