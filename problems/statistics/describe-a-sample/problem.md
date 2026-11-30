---
title: Describe a Sample
difficulty: Easy
order: 1
minutes: 10
tags: variance, standard error, correlation
refs: MIT Quant Bible, §2.2 (Expected Value and Variance) and §4.5 (The Econometrics Perspective); Max Dama on Automated Trading, §6.2 (Multiple Strategies); Bester, Interview Primer, question 8
---
Someone hands you a list of numbers: daily P&L, fill times, forecast errors. Before anything clever, you
summarise it. Write the three summaries every later problem in this topic leans on. Throughout, \(\bar x\) is
the mean of the \(n\) values.

1. The **sample variance** \(s^2 = \frac{1}{n-1}\sum_i (x_i - \bar x)^2\). Note the \(n - 1\).
2. The **standard error of the mean**: the estimated standard deviation of \(\bar x\) itself, treating the
   values as independent draws from one distribution. Express it with \(s\) and \(n\).
3. The **z-scores**: each value's distance from \(\bar x\), measured in units of the sample standard
   deviation \(s\), in the same order as the input.

```
sample_variance(xs: list) -> float
standard_error(xs: list) -> float
z_scores(xs: list) -> list
```

Return `None` from all three when there are fewer than two values. `z_scores` also returns `None` when
\(s = 0\) (every value is the same, so there is no unit to measure in).

### Example
Nine daily P&L numbers with mean 10:

```
xs = [5, 7, 9, 9, 10, 11, 11, 13, 15]
sample_variance(xs) -> 9.0
standard_error(xs)  -> 1.0
z_scores(xs)        -> [-1.6667, -1.0, -0.3333, -0.3333, 0.0, 0.3333, 0.3333, 1.0, 1.6667]

sample_variance([1, 3]) -> 2.0     # dividing by n would give 1.0
```

### Follow-up: how spread combines
**(a)** \(X\) and \(Y\) have variances `var_x` and `var_y` and covariance `cov`. Return the variance of
\(aX + bY\).

```
var_of_linear(var_x: float, var_y: float, cov: float, a: float, b: float) -> float
```

```
var_of_linear(4, 9, 3, 1, -1)       -> 7.0      # a spread: long X, short Y
var_of_linear(1, 1, 0.5, 0.5, 0.5)  -> 0.75
```

**(b)** You average \(n\) quantities. Each has standard deviation \(\sigma\), and every pair of them has the
same correlation \(\rho\). Return the variance of the average.

```
var_of_mean(sigma: float, n: int, rho: float) -> float
```

```
var_of_mean(2, 4, 0)     -> 1.0
var_of_mean(1, 100, 0.5) -> 0.505
```

### Constraints
- Lists hold at most 200 numbers. Tests of the "every value is the same" case use integers, so \(s\) is
  exactly zero.
- \(\sigma \ge 0\), \(n \ge 1\), and \(-\frac{1}{n-1} \le \rho \le 1\) when \(n \ge 2\) (no set of \(n\) variables can
  be more negatively correlated than that).
- Answers are checked to a relative tolerance of \(10^{-9}\) (and an absolute \(10^{-12}\) where the answer is
  zero).

### What the interviewer is probing
- Do you keep three different things apart: the spread of the data (\(s\)), the uncertainty of its average
  (the standard error), and where one point sits in the sample (a z-score)?
- Can you expand the variance of a weighted sum without dropping or mis-signing the cross term?
- Do you see what part (b) says about averaging correlated things, such as overlapping signals or
  autocorrelated returns?
