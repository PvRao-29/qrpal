---
title: Combining Two Estimators
difficulty: Medium
order: 7
minutes: 20
tags: estimation, variance, correlation, weights
refs: Bester, Interview Primer, question 29; Max Dama on Automated Trading, §6.2; Zhou, ch. 4.5 (Optimal hedge ratio)
---
Two desks hand you estimates \(A\) and \(B\) of the same unknown number. Both are unbiased. \(A\) has standard
deviation \(s_1\), \(B\) has standard deviation \(s_2\), and their errors have correlation \(\rho\).

Any weighted average \(w_1 A + (1 - w_1) B\) is still unbiased. Find the weight \(w_1\) that makes its
variance as small as possible, and that smallest variance. The weight may be any real number; it is not
restricted to \([0, 1]\).

```
best_weight(s1: float, s2: float, rho: float) -> list      # [w1, variance]
```

Return `None` when the minimiser is not unique. That happens only when \(\rho = 1\) and \(s_1 = s_2\): the two
estimates then differ by a constant and every weight gives the same variance.

### Example
```
best_weight(1, 1, 0.5) -> [0.5, 0.75]
best_weight(1, 2, 0)   -> [0.8, 0.8]
best_weight(1, 2, 1)   -> [2.0, 0.0]
best_weight(2, 2, 1)   -> None
```

### Follow-up: many independent estimators
Now there are \(n\) unbiased estimators of the same number, mutually **independent**, with the given
variances (not standard deviations). Return the weights, summing to one, of the minimum-variance combination,
in the same order as the input, together with the variance of that combination.

```
inverse_variance(variances: list) -> list      # [[w_1, ..., w_n], combined_variance]
```

```
inverse_variance([1, 4])       -> [[0.8, 0.2], 0.8]
inverse_variance([2, 2, 2, 2]) -> [[0.25, 0.25, 0.25, 0.25], 0.5]
```

### Constraints
- \(s_1, s_2 > 0\), \(-1 \le \rho \le 1\); every variance is positive and \(1 \le n \le 100\).
- Answers are checked to a relative tolerance of \(10^{-9}\) (and an absolute \(10^{-12}\) where the answer is
  zero).

### What the interviewer is probing
- Do you set this up as a one-variable minimisation instead of reaching for a remembered formula?
- Can you say what a weight outside \([0, 1]\) means, and for which \(\rho\) it appears?
- Do you see why averaging helps less and less as the correlation rises, and that the same algebra gives the
  minimum-variance hedge and the two-asset minimum-variance portfolio?
