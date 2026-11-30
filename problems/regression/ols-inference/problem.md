---
title: OLS with Standard Errors
difficulty: Medium
order: 2
minutes: 30
tags: ols, normal equations, standard errors, t-statistic
refs: Bester, Interview Primer, ch. 3.1 (Linear regression: significance tests, least squares); MIT Quant Bible, §4.2 (Regressions); Kolter & Do, Linear Algebra Review, §4.4 (Least Squares)
---
Write the regression routine you normally import. You are given \(n\) observations of \(k\) regressors and a
response, and you fit

$$y_i = \beta_0 + \beta_1 x_{i1} + \dots + \beta_k x_{ik} + \varepsilon_i$$

by ordinary least squares, then report the usual inference table.

```
ols(X: list, y: list) -> dict
```

`X` is a list of \(n\) rows, each a list of \(k\) numbers. It does **not** contain a column of ones: you add the
intercept yourself, and it is the **first** coefficient. Let \(A = [\,1 \mid X\,]\) be the \(n \times p\) design
matrix with \(p = k + 1\). Return a dict with exactly these keys:

| key | value |
|---|---|
| `"beta"` | list of \(p\) coefficients \([\hat\beta_0, \hat\beta_1, \dots, \hat\beta_k]\) minimising \(\mathrm{RSS} = \sum_i (y_i - \hat y_i)^2\) |
| `"sigma2"` | \(\hat\sigma^2 = \mathrm{RSS}/(n - p)\) |
| `"se"` | list of \(p\) standard errors, \(\mathrm{se}_j = \sqrt{\hat\sigma^2\,[(A^\top A)^{-1}]_{jj}}\) |
| `"t"` | list of \(p\) t-statistics for the null \(\beta_j = 0\): \(\hat\beta_j / \mathrm{se}_j\) |
| `"r2"` | \(1 - \mathrm{RSS}/\mathrm{TSS}\) with \(\mathrm{TSS} = \sum_i (y_i - \bar y)^2\) |

Return `None` when the regression is not identified or has no degrees of freedom left:
- \(n \le p\), or
- the columns of \(A\) are linearly dependent, so \(A^\top A\) is singular. Examples: a repeated column, a
  column that is a combination of others, or a constant column (it duplicates the intercept).

Standard library only, so you will need a small linear solver (Gaussian elimination is enough at this size).

### Example
```
ols([[1], [2], [3], [4], [5]], [2, 4, 5, 4, 5]) ->
  {"beta": [2.2, 0.6], "se": [0.938083, 0.282843], "t": [2.345208, 2.121320], "r2": 0.6, "sigma2": 0.8}
```
Here \(\mathrm{RSS} = 2.4\) on \(5 - 2 = 3\) degrees of freedom, and the diagonal of \((A^\top A)^{-1}\) is
\([1.1,\ 0.1]\).

```
ols([[-1, -1], [-1, 1], [1, -1], [1, 1]], [1, 2, 4, 9]) ->
  {"beta": [4.0, 2.5, 1.5], "se": [1.0, 1.0, 1.0], "t": [4.0, 2.5, 1.5], "r2": 0.894737, "sigma2": 4.0}
```
The three columns of \(A\) are orthogonal, so \(A^\top A = 4I\) and each coefficient is a simple average.

### Follow-up: how sure are you about a prediction?
For new regressor values `x0` (a list of \(k\) numbers) the fitted model predicts
\(\hat y_0 = \hat\beta_0 + \sum_j \hat\beta_j x_{0j}\). Return two standard errors, both built from the same
\(\hat\sigma^2\) as above:

```
prediction_se(X: list, y: list, x0: list) -> list      # [se_mean, se_new]
```

- `se_mean`: the standard error of \(\hat y_0\) as an estimate of the **mean** response at `x0` (coefficient
  uncertainty only).
- `se_new`: the standard error of the forecast error \(y_0 - \hat y_0\) for one **new observation** at `x0`,
  whose own noise is independent of the sample and has the same variance.

Return `None` in the same cases as `ols`.

```
prediction_se([[1], [2], [3], [4], [5]], [2, 4, 5, 4, 5], [3]) -> [0.4, 0.979796]
prediction_se([[1], [2], [3], [4], [5]], [2, 4, 5, 4, 5], [5]) -> [0.692820, 1.131371]
```

### Constraints
- \(1 \le k \le 6\), \(1 \le n \le 60\); every row of `X` has length \(k\).
- **Singularity tolerance.** Treat \(A^\top A\) as singular if, during Gaussian elimination with partial
  pivoting, a pivot is smaller in absolute value than \(10^{-9}\) times the largest absolute entry of
  \(A^\top A\). The tests are built so that the exact threshold does not matter: the `None` cases use exact
  dependence with small integers, and every other design is well conditioned. Do not test a pivot with `== 0`:
  in floating point an exactly dependent column often leaves a pivot like \(10^{-15}\) rather than 0.
- Whenever the answer is not `None`, the fit is not perfect and \(y\) is not constant, so every `se` is positive
  and \(\mathrm{TSS} > 0\).
- Numbers are checked to a relative tolerance of \(10^{-6}\).

### What the interviewer is probing
- Can you derive \(\hat\beta = (A^\top A)^{-1} A^\top y\) from the first-order condition, and say where
  \(\sigma^2 (A^\top A)^{-1}\) comes from?
- Do you divide the residual sum of squares by \(n - p\), counting the intercept in \(p\), and can you say why?
- Do you know which assumptions each number relies on: unbiased \(\hat\beta\) needs only exogeneity, the
  standard errors also need homoskedastic, uncorrelated errors?
- Can you tell the uncertainty of a fitted mean from the uncertainty of a single new observation?
