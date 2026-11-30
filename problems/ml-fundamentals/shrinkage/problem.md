---
title: How Much to Shrink
difficulty: Medium
order: 4
minutes: 20
tags: bias-variance, shrinkage, mean squared error
refs: MIT Quant Bible, §4.3 (ridge and lasso as shrinkage methods); Max Dama on Automated Trading, §6.2 (regularising a covariance estimate); Palomar, Backtesting Portfolios (k-fold cross-validation)
---
You observe \(n\) independent draws from a distribution with unknown mean \(\mu\) and standard deviation
\(\sigma\), and compute the sample mean \(\bar x\). Instead of reporting \(\bar x\) you report the shrunk
estimate \(c\,\bar x\), for a constant \(c\) fixed in advance. \(c = 1\) is the usual unbiased estimate; \(c = 0\)
ignores the data and answers zero.

Derive the mean squared error \(E\big[(c\,\bar x - \mu)^2\big]\), and the value of \(c\) that makes it smallest.

```
shrinkage_mse(mu: float, sigma: float, n: int, c: float) -> float
best_shrinkage(mu: float, sigma: float, n: int) -> float
```

### Example
With \(\mu = 2\), \(\sigma = 3\), \(n = 9\):

```
shrinkage_mse(2, 3, 9, 1)   -> 1.0      # the plain sample mean
shrinkage_mse(2, 3, 9, 0)   -> 4.0      # always answering zero
best_shrinkage(2, 3, 9)     -> 0.8
shrinkage_mse(2, 3, 9, 0.8) -> 0.8      # biased, and better than the unbiased 1.0
```

### Follow-up: the same trade-off inside ridge regression
In a regression whose design matrix has orthonormal columns, the least-squares coefficients are independent with
\(\hat b_j \sim N(\beta_j, \sigma^2)\), and ridge with penalty \(\lambda \ge 0\) replaces each of them by
\(\hat b_j / (1 + \lambda)\). Return the **total** mean squared error over the \(p\) coefficients,

$$\sum_{j=1}^{p} E\left[\Big(\frac{\hat b_j}{1 + \lambda} - \beta_j\Big)^{2}\right],$$

and the single \(\lambda \ge 0\), shared by all coefficients, that minimises it.

```
ridge_mse_orthonormal(beta: list, sigma: float, lam: float) -> float
best_lambda(beta: list, sigma: float) -> float
```

If every \(\beta_j\) is zero, more shrinkage is always better and no finite \(\lambda\) is optimal: `best_lambda`
returns `None`.

```
ridge_mse_orthonormal([1, 2], 1, 0) -> 2.0       # least squares
ridge_mse_orthonormal([1, 2], 1, 1) -> 1.75
best_lambda([1, 2], 1)              -> 0.4
best_lambda([2], 1)                 -> 0.25
best_lambda([0, 0], 1)              -> None
```

### Constraints
- \(\sigma > 0\) is a standard deviation, not a variance. \(n \ge 1\). \(\mu\) and the \(\beta_j\) may be negative
  or zero. \(c\) can be any real number, including values above 1. `beta` has between 1 and 5 entries.
- Answers are checked to a relative tolerance of \(10^{-9}\). These are closed forms; do not simulate.

### What the interviewer is probing
- Do you split the error into bias squared plus variance without being asked?
- Do you see that the best \(c\) is strictly below 1 whenever there is noise, so the unbiased estimator is never
  the most accurate one, and can you say why in one sentence?
- Do you notice the catch: the best amount of shrinkage depends on the very thing you are estimating? What do
  people do about that?
- Can you carry the one-line argument over to ridge and read off how \(\lambda\) should scale with noise and signal?
