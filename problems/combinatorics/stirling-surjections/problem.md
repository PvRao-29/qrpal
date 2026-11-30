---
title: Stirling Numbers and Onto Maps
difficulty: Medium
order: 11
minutes: 20
tags: stirling numbers, surjections, set partitions
---
Four counts that come up whenever \(n\) distinct things are grouped or assigned:

- `stirling2(n, k)`: the number of ways to split \(\{1, \dots, n\}\) into \(k\) non-empty, **unlabelled** groups (the
  groups have no order and no names);
- `surjections(n, k)`: the number of functions from an \(n\)-element set **onto** a \(k\)-element set (every element of
  the target is hit), i.e. ways to put \(n\) distinct balls into \(k\) labelled boxes with no box empty;
- `bell(n)`: the number of ways to split \(\{1, \dots, n\}\) into any number of non-empty unlabelled groups;
- `stirling1(n, k)`: the number of permutations of \(\{1, \dots, n\}\) with exactly \(k\) cycles.

```
stirling2(n: int, k: int) -> int
surjections(n: int, k: int) -> int
bell(n: int) -> int
stirling1(n: int, k: int) -> int
```

### Example
```
stirling2(4, 2)     -> 7       # {1}{234}, {2}{134}, {3}{124}, {4}{123}, {12}{34}, {13}{24}, {14}{23}
surjections(4, 2)   -> 14      # each split, with the two groups sent to box A and box B in either order
bell(4)             -> 15
stirling1(4, 2)     -> 11      # 8 permutations with a 3-cycle and a fixed point, 3 with two 2-cycles
stirling2(10, 3)    -> 9330
```

Conventions: everything with \(n = k = 0\) is 1 (the empty set has one partition, into zero groups, and one
function onto the empty set). With \(k > n\), or \(k = 0 < n\), the counts are 0.

### Follow-up: how many groups?
A partition of \(\{1, \dots, n\}\) is chosen uniformly at random among all \(B(n)\) of them. Return the expected number of
groups.

```
expected_blocks(n: int) -> float
```

```
expected_blocks(3) -> 2.0       # 1 x {123}, 3 x two groups, 1 x {1}{2}{3}: (1 + 6 + 3) / 5
```

### Constraints
- \(0 \le n \le 500\), any integer \(k\) (return 0 when \(k < 0\)). Exact integers, up to about 1,150 digits.
- `expected_blocks`: \(0 \le n \le 400\), relative tolerance \(10^{-9}\). (\(n = 0\): the one partition has 0 groups.)

### What the interviewer is probing
- Can you derive each recurrence by asking what happens to the last element (alone, or added to an existing
  group or cycle), and say why the multipliers differ (\(k\) choices versus \(n - 1\))?
- Do you see the factor \(k!\) between "unlabelled groups" and "labelled boxes", and the inclusion-exclusion formula
  for onto maps?
- For the follow-up, can you find the expectation without the whole distribution, by counting pairs (partition,
  marked group) a different way?
