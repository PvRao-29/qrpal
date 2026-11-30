---
title: Fitting an AR(1)
difficulty: Medium
order: 5
minutes: 25
tags: ar(1), ols, mean reversion, unit root
refs: Bester, Interview Primer, question 18 (the AR(1) process) and section 3.2 (Simple linear regression); Max Dama on Automated Trading, §4.8 (Toolbox: regression)
---
You are handed a series \(x_0, x_1, \dots, x_{n-1}\) (a spread, say) and asked how strongly it mean-reverts. The
working model is

$$x_t = c + \phi\,x_{t-1} + \varepsilon_t .$$

Estimate \(c\) and \(\phi\) by **ordinary least squares**: regress \(x_t\) on \(x_{t-1}\) with an intercept, using
the \(n - 1\) consecutive pairs \((x_{t-1}, x_t)\) for \(t = 1, \dots, n-1\).

```
fit_ar1(xs: list) -> list        # [c_hat, phi_hat]
```

Return `None` if \(n < 3\), or if the regressor values \(x_0, \dots, x_{n-2}\) are all equal (the slope is then
undefined).

### Example
`xs = [1, 2, 2, 3]` gives the pairs \((1, 2), (2, 2), (2, 3)\). The least-squares line through them is
\(x_t = 1.5 + 0.5\,x_{t-1}\):

```
fit_ar1([1, 2, 2, 3])      -> [1.5, 0.5]
fit_ar1([1, 2, 4, 8, 16])  -> [0.0, 2.0]     # doubles every step
fit_ar1([4, 4, 4, 9])      -> None           # the regressor 4, 4, 4 never moves
```

### Follow-up: is the mean reversion real?
A \(\hat\phi\) below 1 only means something next to its standard error.

```
residual_sd(xs: list) -> float
mean_reversion_t(xs: list) -> float
```

With \(m = n - 1\) pairs and residuals \(e_t = x_t - \hat c - \hat\phi\,x_{t-1}\):

- `residual_sd` is \(s = \sqrt{\sum_t e_t^2 / (m - 2)}\). The divisor is the number of pairs minus the two fitted
  parameters.
- `mean_reversion_t` is \(\dfrac{\hat\phi - 1}{\mathrm{se}(\hat\phi)}\) with the usual OLS standard error
  \(\mathrm{se}(\hat\phi) = s \big/ \sqrt{\sum_t (x_{t-1} - \bar x_{\text{lag}})^2}\), where
  \(\bar x_{\text{lag}}\) is the mean of the regressor values \(x_0, \dots, x_{n-2}\). It measures how many
  standard errors \(\hat\phi\) sits below the random-walk value 1.

Both return `None` when `fit_ar1` does, and also when \(n < 4\) (no degrees of freedom left).
`mean_reversion_t` also returns `None` when the fit is perfect (every residual is zero): the standard error is
then zero and the ratio is undefined.

```
residual_sd([1, 2, 2, 3])        -> 0.7071067811865476     # residuals 0, -0.5, 0.5; sqrt(0.5 / 1)
mean_reversion_t([1, 2, 2, 3])   -> -0.5773502691896258    # (0.5 - 1) / 0.8660254
```

### Constraints
- \(0 \le n \le 500\), \(|x_t| \le 1000\).
- Checked to a relative tolerance of \(10^{-6}\) (absolute \(10^{-9}\) near zero).
- Tests of `mean_reversion_t` never use a series that the fitted line reproduces exactly, so
  \(\mathrm{se}(\hat\phi) > 0\) whenever a number is expected.
- Standard library only: write the regression out, it is two sums.

### What the interviewer is probing
- Do you set the regression up correctly: which values are the regressor, which are the response, and that each
  has its **own** mean (they differ by the end points)?
- Do you know the degrees of freedom of the residual variance and where the standard error of a slope comes from?
- Do you know that this t-statistic cannot be read off a Student-t table when the null is a random walk, and that
  \(\hat\phi\) is biased downward in short samples?
