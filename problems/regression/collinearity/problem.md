---
title: Collinear Regressors
difficulty: Medium
order: 5
minutes: 25
tags: multicollinearity, vif, standard errors
refs: MIT Quant Bible, §4.4 (Brainteasers about Regression); Bester, Interview Primer, ch. 3.1.2 (If assumptions don't hold: no multicollinearity); Max Dama on Automated Trading, §3.3 (Retention of Coursework)
---
Your regressors move together and the standard errors have blown up. Put a number on it.

`X` is a list of \(n\) rows of \(k\) regressors (no column of ones). For each column \(j\), regress that column on
all the **other** columns plus an intercept and call the fit \(R_j^2\). The **variance inflation factor** is

$$\mathrm{VIF}_j = \frac{1}{1 - R_j^2}.$$

```
vif(X: list) -> list        # [VIF_0, ..., VIF_{k-1}]
```

With a single column there is nothing to regress on except the intercept, so \(R_0^2 = 0\) and the answer is
`[1.0]`.

Return `None` for the whole call if the columns of \([\,1 \mid X\,]\) are linearly dependent, that is, if any
column is constant or is an exact linear combination of the other columns and the intercept (\(R_j^2 = 1\)).
This always happens when \(n \le k\).

### Example
```
vif([[-1, -1], [-1, 1], [1, -1], [1, 1]])            -> [1.0, 1.0]      # orthogonal columns
vif([[-2, -1], [-1, -1], [0, 0], [1, 1], [2, 1]])    -> [10.0, 10.0]    # squared correlation 0.9
vif([[1, 7], [2, 7], [4, 7], [8, 7]])                -> None            # constant column
```

### Follow-up: two regressors
You regress \(y\) on two regressors and an intercept. Both regressors are standardised (sample mean 0, sample
variance 1) and their sample correlation is \(\rho\). The sample size and the error variance \(\sigma^2\) are
held fixed, and \(\mathrm{Var}(\hat\beta) = \sigma^2 (A^\top A)^{-1}\) as usual.

```
se_inflation(rho: float) -> float       # se of a slope at correlation rho, divided by its value at rho = 0
coef_correlation(rho: float) -> float   # correlation between the two slope estimates
```

Both return `None` when \(|\rho| = 1\) (the slopes are not identified).

```
se_inflation(0.6)     -> 1.25
coef_correlation(0.6) -> -0.6
```

### Constraints
- \(1 \le k \le 6\), \(2 \le n \le 60\), every row has length \(k\); \(-1 \le \rho \le 1\).
- **Tolerance for dependence.** Return `None` if a column is constant or if \(1 - R_j^2 < 10^{-9}\) for some
  \(j\). The tests are built so the exact threshold does not matter: the `None` cases use exact dependence with
  small integers (which floating point may turn into a pivot of \(10^{-16}\) rather than 0), and every other
  design has all VIFs below 100. The `None` cases for \(|\rho| = 1\) use exactly \(\pm 1\).
- `vif` is checked to a relative tolerance of \(10^{-6}\), the two closed forms to \(10^{-9}\).

### What the interviewer is probing
- Do you know what collinearity does **not** break (unbiasedness, fitted values, \(R^2\)) as well as what it does
  (the precision of individual coefficients)?
- Can you derive the inflation from \((A^\top A)^{-1}\) for two regressors, including the sign of the correlation
  between the estimates?
- Do you see why the sum of two collinear coefficients is well determined while their difference is not?
- Can you name remedies and their costs: drop a variable, combine them, ridge?
