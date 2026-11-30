---
title: Standard Errors You Can Believe
difficulty: Hard
order: 11
minutes: 40
tags: robust standard errors, heteroskedasticity, newey-west, autocorrelation
refs: Bester, Interview Primer, ch. 3.1.2 (If assumptions don't hold: constant variance, independence of errors); MIT Quant Bible, §4.4 (Brainteasers about Regression: the homoskedasticity and no-autocorrelation assumptions); Max Dama on Automated Trading, §4.8 (Toolbox: regression)
---
The standard errors every regression package prints come from \(\mathrm{Var}(\hat\beta) = \sigma^2 (A^\top A)^{-1}\).
That formula assumes the errors all have the same variance and are uncorrelated with each other. Returns do
neither: volatility clusters, and overlapping returns share days. The coefficients are the same either way, but
the t-statistics you would report are not.

Go back one step. With \(A = [\,1 \mid X\,]\) and \(y = A\beta + \varepsilon\),

$$\hat\beta = \beta + (A^\top A)^{-1} A^\top \varepsilon
\quad\Longrightarrow\quad
\mathrm{Var}(\hat\beta) = (A^\top A)^{-1}\,\big(A^\top \Omega A\big)\,(A^\top A)^{-1}, \qquad \Omega = \mathrm{Var}(\varepsilon),$$

whatever \(\Omega\) is. The middle factor is unknown; estimate it from the OLS residuals \(e_i\) and the rows
\(a_i^\top\) of \(A\).

### Part 1: unequal variances (White, "HC0")
If the errors are uncorrelated but have different variances, \(\Omega\) is diagonal and the estimate is

$$\hat S = \sum_{i=1}^{n} e_i^2\, a_i a_i^\top, \qquad
\widehat{\mathrm{Var}}(\hat\beta) = (A^\top A)^{-1}\, \hat S\, (A^\top A)^{-1}.$$

Return the square roots of its diagonal, **intercept first**, with no small-sample correction (no
\(n/(n - p)\) factor).

```
robust_se(X: list, y: list) -> list
```

`X` is a list of \(n\) rows of \(k\) regressors, without a column of ones; you add the intercept.

### Example
```
robust_se([[1], [2], [3], [4], [5]], [2, 4, 5, 4, 5]) -> [0.741350, 0.185472]
```
The fit is \(\hat y = 2.2 + 0.6x\) with residuals \((-0.8, 0.6, 1.0, -0.6, -0.2)\). The classical standard errors
for the same data are \([0.938083, 0.282843]\).

```
robust_se([[-1, -1], [-1, 1], [1, -1], [1, 1]], [1, 2, 4, 9]) -> [0.5, 0.5, 0.5]     # classical: [1.0, 1.0, 1.0]
```

### Follow-up: errors that are correlated in time (Newey-West)
Now the rows are in time order and neighbouring errors may be correlated, so \(\Omega\) has off-diagonal
entries. Add the cross terms up to `lags` periods apart, with weights that fade linearly (Bartlett weights):

$$\hat S = \sum_{t=1}^{n} e_t^2\, a_t a_t^\top
\;+\; \sum_{l=1}^{L} w_l \sum_{t=l+1}^{n} e_t\, e_{t-l}\,\big(a_t a_{t-l}^\top + a_{t-l} a_t^\top\big),
\qquad w_l = 1 - \frac{l}{L + 1},$$

with \(L =\) `lags`, and the same sandwich \((A^\top A)^{-1} \hat S (A^\top A)^{-1}\). Again return the square
roots of the diagonal, intercept first, with no small-sample correction.

```
newey_west_se(X: list, y: list, lags: int) -> list
```

```
newey_west_se([[1], [2], [3], [4], [5]], [2, 4, 5, 4, 5], 0) -> [0.741350, 0.185472]     # no lags: Part 1
newey_west_se([[1], [2], [3], [4], [5]], [2, 4, 5, 4, 5], 1) -> [0.659090, 0.164924]
```

### Constraints
- \(1 \le k \le 4\), \(k + 1 < n \le 300\), \(0 \le\) `lags` \(\le \min(n - 1, 12)\).
- \(A\) always has full column rank and is well conditioned, so there is no `None` case. A perfect fit has
  residuals of zero and standard errors of zero.
- Numbers are checked to a relative tolerance of \(10^{-6}\) (absolute \(10^{-9}\), which covers the perfect fit).

### What the interviewer is probing
- Do you know which regression outputs survive heteroskedasticity and autocorrelation (the coefficients) and
  which do not (the standard errors, hence every t-statistic and p-value)?
- Can you derive the sandwich from \(\hat\beta - \beta = (A^\top A)^{-1} A^\top \varepsilon\) and say why the
  classical formula is the special case \(\Omega = \sigma^2 I\)?
- Can you say when the robust number is larger than the classical one, when it is smaller, and what that
  depends on?
- Do you connect the lag terms to overlapping returns and duplicated rows, and know what "robust" still does
  not protect you from?
