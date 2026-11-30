---
title: Sums of Dice
difficulty: Easy
order: 4
minutes: 10
tags: dice, convolution, variance
refs: Conroy, A Collection of Dice Problems, problem 27 and Appendix C (Dice Sums and Generating Functions); MIT Quant Bible, §2.2 (Expected value and variance)
---
You throw \(n\) fair dice, each with faces \(1, 2, \dots, s\), and add them up. The total can be anything from
\(n\) to \(ns\).

Return the probability of every possible total as a list, in increasing order of the total: the first entry is
\(P(\text{total} = n)\) and the last is \(P(\text{total} = ns)\), so the list has \(n(s-1) + 1\) entries.

```
sum_distribution(n: int, sides: int) -> list[float]
```

### Example
```
sum_distribution(1, 6) -> [1/6, 1/6, 1/6, 1/6, 1/6, 1/6]
sum_distribution(2, 6) -> [1/36, 2/36, 3/36, 4/36, 5/36, 6/36, 5/36, 4/36, 3/36, 2/36, 1/36]
sum_distribution(3, 2) -> [0.125, 0.375, 0.375, 0.125]      # totals 3, 4, 5, 6
```
Two dice total 4 in three ways out of 36 (1+3, 2+2, 3+1), which is the third entry of the second list.

Add the dice one at a time. If you already know the distribution of the total of \(k\) dice, then \(k + 1\) dice
total \(t\) exactly when the first \(k\) total \(t - j\) and the new die shows \(j\), for one of the faces \(j\).

### Follow-up: two numbers and a tail
The mean and the variance of the total have closed forms. Find them, and return them without building the
distribution. Then return the probability that the total is at least \(t\).

```
sum_mean_variance(n: int, sides: int) -> list[float]       # [mean, variance]
prob_sum_at_least(n: int, sides: int, t: int) -> float      # P(total >= t)
```

```
sum_mean_variance(2, 6)      -> [7.0, 5.8333333333]    # the variance is 35/6
prob_sum_at_least(2, 6, 10)  -> 0.1666666667           # 6/36
prob_sum_at_least(3, 6, 11)  -> 0.5
prob_sum_at_least(2, 6, 2)   -> 1.0                    # every total is at least 2
prob_sum_at_least(2, 6, 13)  -> 0.0
```
The variance is that of the random total itself, \(E[(T - E[T])^2]\); there is no sample and so no \(n - 1\)
correction.

### Constraints
- \(1 \le n \le 25\), \(1 \le\) `sides` \(\le 20\), \(0 \le t \le 1000\)
- If \(t\) is at or below the smallest total the tail is 1.0; if it is above the largest total it is 0.0.
- Every number is checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)). Listing all
  \(s^n\) outcomes is far too slow for the larger cases, and a normal approximation is not accurate enough.

### What the interviewer is probing
- Do you build the distribution by conditioning on one die at a time (a convolution), instead of listing
  outcomes?
- Do you know the mean and variance of a sum without its distribution: means always add, variances add for
  independent terms?
- Do you check your work with symmetry? The list reads the same in both directions.
