---
title: Permutations by Descents
difficulty: Medium
order: 17
minutes: 20
tags: eulerian numbers, permutation statistics, bijections
---
A **descent** of a permutation \(\sigma\) of \(\{1, \dots, n\}\) is a position \(i < n\) with \(\sigma(i) > \sigma(i + 1)\). A sequence with \(k\)
descents splits into \(k + 1\) maximal increasing runs, so descents count the "up-runs" of a price path, or how far a
list is from sorted in one direction.

```
eulerian(n: int, k: int) -> int                     # permutations of n with exactly k descents
prob_at_most_descents(n: int, k: int) -> float      # P(at most k descents) for a uniform random permutation
descent_mean_var(n: int) -> list                    # [mean, variance] of the number of descents
```

### Example
```
eulerian(3, 1)                -> 4       # 132, 213, 231, 312
eulerian(4, 1)                -> 11
eulerian(10, 4)               -> 1310354
prob_at_most_descents(4, 1)   -> 0.5     # (1 + 11) / 24
descent_mean_var(2)           -> [0.5, 0.25]
```

### Follow-up: excedances
An **excedance** is a position \(i\) with \(\sigma(i) > i\). Return the number of permutations of \(n\) with exactly \(k\)
excedances.

```
count_excedances(n: int, k: int) -> int
```

```
count_excedances(3, 1) -> 4      # 132, 213, 312, 321
```

### Constraints
- `eulerian`, `count_excedances`: \(0 \le n \le 500\), any integer \(k\). The empty permutation (\(n = 0\)) and the one
  permutation of 1 element have 0 descents and 0 excedances. Exact integers.
- `prob_at_most_descents`: \(1 \le n \le 500\); relative tolerance \(10^{-9}\), no absolute tolerance.
- `descent_mean_var`: \(1 \le n \le 10^9\); relative tolerance \(10^{-9}\) (absolute \(10^{-12}\) for \(n = 1\), where both are 0).

### What the interviewer is probing
- Can you find the recursion by inserting the largest value and asking where it may go without creating a descent?
- For the moments: are adjacent descent indicators independent? What is their covariance?
- For the follow-up: can you test a conjecture ("the same numbers") on small cases, and do you know a reason it holds?
