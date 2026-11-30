---
title: Counting Inversions
difficulty: Medium
order: 15
minutes: 20
tags: inversions, permutation statistics, generating functions
---
An **inversion** of a permutation \(\sigma\) of \(\{1, \dots, n\}\) is a pair of positions \(i < j\) with \(\sigma(i) > \sigma(j)\): two
items out of order. It is the number of adjacent swaps bubble sort needs, and the number of discordant pairs when
you compare a ranking with the true order (Kendall's tau). A permutation has between 0 and \(\binom n2\) inversions.

```
inversion_count(n: int, k: int) -> int                  # permutations of n with exactly k inversions
prob_at_most_inversions(n: int, k: int) -> float        # P(at most k) for a uniform random permutation
inversion_mean_var(n: int) -> list                      # [mean, variance] of the inversion count
```

### Example
```
inversion_count(4, 2)            -> 5       # 1342, 1423, 2143, 2314, 3124
inversion_count(10, 5)           -> 1068
prob_at_most_inversions(4, 1)    -> 0.1666...   # 4 of 24: the identity and three adjacent swaps
inversion_mean_var(3)            -> [1.5, 0.91666...]
```

Read as a test: if a model ranks \(n\) assets and the realised ranking has at most \(k\) inversions against it,
`prob_at_most_inversions(n, k)` is the exact one-sided p-value under "the model's ranking is noise".

### Constraints
- `inversion_count`: \(0 \le n \le 200\), any integer \(k\) (0 outside \(0..\binom n2\)). Exact integers. For \(n = 0\) and \(n = 1\)
  there is one permutation, with 0 inversions.
- `prob_at_most_inversions`: \(1 \le n \le 200\), any integer \(k\). Relative tolerance \(10^{-9}\), no absolute tolerance
  (lower tails such as 30 inversions among 150 items, about \(10^{-229}\), are tiny but above the float range).
- `inversion_mean_var`: \(1 \le n \le 10^6\), relative tolerance \(10^{-9}\).
- Enumerating permutations stops at about \(n = 10\).

### What the interviewer is probing
- Can you build permutations one value at a time and see that each new value adds an independent, uniform number of
  inversions?
- Can you turn that into a product generating function, and compute its coefficients with prefix sums rather than
  a triple loop?
- For the moments: do you see the independence (which makes the variance a plain sum), or can you do it with pair
  indicators and their covariances?
