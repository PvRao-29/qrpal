---
title: Within and Between
difficulty: Medium
order: 8
minutes: 20
tags: variance, law of total variance, r-squared, mixture
refs: MIT Quant Bible, §4.5 (The Econometrics Perspective) and §2.2 (Expected Value and Variance); Bester, Interview Primer, appendix A.6 (Law of Total Expectation)
---
Your daily P&L numbers are tagged by regime (or by desk, or by weekday). How much of their overall spread
comes from the groups sitting at different levels, and how much from the spread inside each group?

`groups` is a list of non-empty lists of numbers. Let \(N\) be the total count, \(n_g\), \(m_g\) and \(v_g\)
the size, mean and variance of group \(g\), and \(m\) the mean of all \(N\) values pooled. Every variance in
this problem is a **population** variance (divide by the count, not by the count minus one). Return three
numbers, in this order:

- **within**: the size-weighted average of the group variances, \(\sum_g \frac{n_g}{N} v_g\);
- **between**: the size-weighted variance of the group means around the pooled mean,
  \(\sum_g \frac{n_g}{N}(m_g - m)^2\);
- **total**: the variance of all \(N\) values pooled, computed directly from the pooled data.

```
variance_decomposition(groups: list) -> list      # [within, between, total]
```

### Example
```
variance_decomposition([[1, 3], [5, 7, 9]]) -> [2.0, 6.0, 8.0]
```

The group means are 2 and 7 and the group variances are 1 and \(8/3\). The pooled mean is 5, so
within \(= (2 \cdot 1 + 3 \cdot \tfrac83)/5 = 2\) and between \(= (2 \cdot 9 + 3 \cdot 4)/5 = 6\). The first two
numbers add up to the third. That is not a coincidence of this example, and you should be able to say why.

### Follow-up: variance explained, and the same law for a mixture
**(a)** Return the share of the total variance that the grouping accounts for, between divided by total.
Return `None` when the total variance is zero.

```
variance_explained(groups: list) -> float
```

```
variance_explained([[1, 3], [5, 7, 9]]) -> 0.75
```

**(b)** Now there is no data, only a model. Each day is in regime \(g\) with probability \(w_g\), and given
the regime the day's P&L has mean \(\mu_g\) and standard deviation \(\sigma_g\). Return the variance of one
day's P&L.

```
mixture_variance(weights: list, means: list, sds: list) -> float
```

```
mixture_variance([0.5, 0.5], [0, 0], [1, 3])  -> 5.0
mixture_variance([0.9, 0.1], [1, -5], [1, 4]) -> 5.74
```

### Constraints
- 1 to 50 groups, each with 1 to 200 values. Tests of the zero-variance case use integers, so the total is
  exactly zero.
- The weights are positive and sum to 1; the three lists in part (b) have the same length (1 to 50), and
  every \(\sigma_g \ge 0\).
- Answers are checked to a relative tolerance of \(10^{-9}\) (and an absolute \(10^{-12}\) where the answer is
  zero).

### What the interviewer is probing
- Do you weight by group size, and can you show why the cross term disappears so the two pieces add up
  exactly?
- Do you recognise between / total as the \(R^2\) of a regression on group dummies?
- In part (b), do you remember the second term? Averaging the regime variances is not enough when the regime
  means differ, and averaging the standard deviations is never right.
