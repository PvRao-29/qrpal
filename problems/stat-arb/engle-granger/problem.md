---
title: Engle and Granger
difficulty: Medium
order: 7
minutes: 25
tags: cointegration, unit root, ols, t-statistic
---
Two prices that each wander like random walks are **cointegrated** if some combination of them,
\(e_t = y_t - \alpha - \beta x_t\), is stationary. The Engle-Granger test checks this in two steps: estimate the
combination by regression, then ask whether its residual still has a unit root.

**Step 1.** OLS of \(y\) on \(x\) with an intercept gives \(\hat\alpha, \hat\beta\) and the residuals
\(e_t = y_t - \hat\alpha - \hat\beta x_t\), \(t = 0, \dots, n-1\).

**Step 2: the augmented Dickey-Fuller regression** with \(p\) lags and **no constant**. With
\(\Delta e_t = e_t - e_{t-1}\), fit by OLS

$$\Delta e_t = \gamma\,e_{t-1} + \sum_{j=1}^{p}\delta_j\,\Delta e_{t-j} + \varepsilon_t, \qquad t = p+1, \dots, n-1,$$

which has \(m = n - 1 - p\) rows and \(k = p + 1\) coefficients. With \(s^2 = \mathrm{RSS}/(m - k)\) and the usual OLS
standard error \(\mathrm{se}(\hat\gamma) = \sqrt{s^2\,[(X^\top X)^{-1}]_{11}}\), the ADF statistic is
\(\hat\gamma/\mathrm{se}(\hat\gamma)\). Strongly negative means the spread is pulled back: evidence of cointegration.

```
adf_stat(series: list, lags: int) -> float         # step 2 on a given series
engle_granger(y: list, x: list, lags: int) -> list  # [beta, alpha, adf statistic of the residuals]
```

Return `None` when the statistic is undefined: \(m - k < 1\), a singular regression, a perfect ADF fit (RSS = 0), a
constant \(x\), or legs that are exactly collinear (all step-1 residuals zero). Return the statistic itself, not a
p-value.

### Example
```
adf_stat([1, -1, 2, 0], 0)    -> -2.7774602993176543     # gamma = -1.5, s^2 = 1.75, se^2 = 1.75 / 6

x = [10, 11, 13, 12, 14, 15, 14, 16, 17, 16]
y = [21, 23, 26, 25, 29, 31, 28, 33, 34, 33]
engle_granger(y, x, 0)        -> [1.945378151260504, 1.453781512605044, -5.210749864627926]
engle_granger(y, x, 1)        -> [1.945378151260504, 1.453781512605044, -2.624405436784304]
```

### Follow-up: a spread you did not estimate
If the hedge ratio was fixed in advance (a share-class pair, an ETF against its basket), the spread is a single given
series, and its level need not be zero. Return the ADF statistic of the same regression **with a constant** added:

```
adf_stat_const(series: list, lags: int) -> float

adf_stat_const([1, -1, 2, 0, 1], 0)   -> -4.242640687119286     # -3 sqrt(2)
```

### Constraints
- \(0 \le p \le 3\), \(n \le 1000\), prices with at most 3 decimals.
- Checked to a relative tolerance of \(10^{-8}\) (absolute \(10^{-9}\)).
- Degenerate tests are exact: collinear legs are integers on an exact line, and a perfect ADF fit is an exact
  geometric decay in binary fractions. A float tolerance that treats a step-1 residual sum of squares below
  \(10^{-12} S_{yy}\), or an ADF RSS below \(10^{-20} \sum \Delta e_t^2\), as zero is safe.

### What the interviewer is probing
- Can you set up the ADF regression with the right rows, lags and degrees of freedom, and compute a coefficient's
  standard error from \((X^\top X)^{-1}\)?
- Do you know the statistic is not Student-t: under the null of no cointegration its 5% critical value is about
  \(-3.34\) for two series (Engle-Granger), \(-2.86\) for a single given series with a constant (Dickey-Fuller),
  not \(-1.65\)?
- Do you see why estimating \(\beta\) first makes the critical value more negative, and what the lags are for?
