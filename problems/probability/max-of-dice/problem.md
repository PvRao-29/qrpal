---
title: Highest and Lowest of k Dice
difficulty: Medium
order: 6
minutes: 20
tags: order statistics, expectation, tail sums
refs: Conroy, A Collection of Dice Problems, problem 13; Zhou, ch. 4.6 (Expected value of max and min)
---
Roll \(k\) fair dice, each with faces \(1, 2, \dots,\) `sides`. Return the expected value of the largest face
showing, and the expected value of the smallest.

```
expected_max(sides: int, k: int) -> float
expected_min(sides: int, k: int) -> float
```

### Example
```
expected_max(6, 2)   -> 4.47222...   # 161/36
expected_min(6, 2)   -> 2.52777...   # 91/36
expected_max(6, 1)   -> 3.5
expected_max(20, 2)  -> 13.825       # a d20 rolled "with advantage"
```

### Follow-up: the continuous version, and the whole distribution
Draw \(n\) independent Uniform(0, 1) numbers and sort them. Return the expected value of the \(j\)-th smallest
(\(j = 1\) is the minimum, \(j = n\) the maximum).

Back to dice: return the probability that the largest of \(k\) dice is exactly \(m\).

```
expected_order_stat(n: int, j: int) -> float
prob_max_equals(sides: int, k: int, m: int) -> float
```

```
expected_order_stat(4, 4)   -> 0.8
expected_order_stat(2, 1)   -> 0.33333...
prob_max_equals(6, 2, 6)    -> 0.30555...   # 11/36
```

### Constraints
- \(1 \le\) `sides` \(\le 1000\), \(1 \le k \le 50\), \(1 \le j \le n \le 1000\), \(1 \le m \le\) `sides`
- Answers are checked to a relative tolerance of \(10^{-9}\). Listing all \(\texttt{sides}^k\) rolls is hopeless;
  \(O(\texttt{sides})\) work is enough.

### What the interviewer is probing
- Do you go through the CDF ("all \(k\) dice are at most \(m\)") instead of attacking the pmf head-on?
- Do you know the tail-sum formula \(E[X] = \sum_{m \ge 1} P(X \ge m)\), and the symmetry that hands you the minimum for free?
- Can you carry the idea over to the continuous case and explain \(j/(n+1)\) without integrating?
