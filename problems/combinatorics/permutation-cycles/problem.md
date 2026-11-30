---
title: Cycles of a Random Permutation
difficulty: Medium
order: 13
minutes: 25
tags: permutation statistics, stirling numbers, indicators
---
Shuffle \(n\) cards so that all \(n!\) orders are equally likely and read the result as a permutation \(\sigma\) of
\(\{1, \dots, n\}\). Follow \(1 \to \sigma(1) \to \sigma(\sigma(1)) \to \dots\) until you return to 1: that is the cycle of 1. Every element
lies in exactly one cycle. Let \(K\) be the number of cycles.

A **record** (left-to-right maximum) of the sequence \(\sigma(1), \dots, \sigma(n)\) is a position whose value exceeds every value
before it; the first position is always a record.

```
prob_k_cycles(n: int, k: int) -> float      # P(K = k)
prob_k_records(n: int, k: int) -> float     # P(the sequence has exactly k records)
cycle_mean_var(n: int) -> list              # [E K, Var K]
```

### Example
```
prob_k_cycles(3, 1)    -> 0.3333...    # (1 2 3) and (1 3 2)
prob_k_cycles(3, 2)    -> 0.5          # three transpositions
prob_k_records(3, 2)   -> 0.5          # 132, 213, 231
prob_k_cycles(4, 2)    -> 0.4583...    # 11 / 24
cycle_mean_var(3)      -> [1.8333..., 0.4722...]
```

### Follow-up: no long cycles
Return the probability that **every** cycle has length at most \(m\).

```
prob_longest_at_most(n: int, m: int) -> float
```

```
prob_longest_at_most(4, 2)     -> 0.41666...   # 10 involutions of 24 permutations
prob_longest_at_most(3, 1)     -> 0.16666...   # only the identity
prob_longest_at_most(100, 50)  -> 0.3118278...
```

The last number is the "100 prisoners" puzzle: each prisoner opens 50 of 100 boxes by following the cycle that
starts at their own number, and all of them find their name exactly when no cycle is longer than 50.

### Constraints
- `prob_k_cycles`, `prob_k_records`: \(1 \le n \le 500\), any integer \(k\) (0 if impossible). The tests only ask
  for probabilities above \(10^{-300}\), but intermediate counts reach \(500! \approx 10^{1134}\): work with exact integers
  or logarithms, not plain floats.
- `cycle_mean_var`: \(1 \le n \le 10^6\).
- `prob_longest_at_most`: \(1 \le m\), and either \(0 \le n \le 3000\) or \(n \le 10^6\) with \(m \ge n/2\). The empty permutation
  (\(n = 0\)) has no cycles, so the probability is 1. With short cycles the answer can be as small as \(10^{-250}\):
  check how your recursion behaves there, because the tolerance is relative.
- Relative tolerance \(10^{-9}\), no absolute tolerance.

### What the interviewer is probing
- Can you count permutations by cycles with a recursion (what does element \(n\) do?), and see that the same
  recursion counts records?
- Do you write \(K\) as a sum of independent indicators to get the mean and variance without the distribution?
- For the follow-up: what is the distribution of the length of the cycle containing a given element, and how does
  that give a recursion for "no cycle longer than \(m\)"?
