---
title: Leave-One-Out Without Refitting
difficulty: Hard
order: 10
minutes: 40
timeout: 10
tags: cross-validation, leverage, hat matrix, ridge
refs: MIT Quant Bible, §4.2 (Regressions: the hat matrix) and §4.3 (ridge regression); Palomar, Backtesting Portfolios (k-fold cross-validation backtesting); Max Dama on Automated Trading, §4.8 (Toolbox: trim outliers)
---
In-sample error flatters a regression, because every point helped to fit the line that is then judged on it.
The honest version is **leave-one-out cross-validation**: for each row \(i\), fit the model on the other
\(n - 1\) rows, predict \(y_i\) from \(x_i\), and record the miss.

`X` is a list of \(n\) rows of \(k\) regressors (no column of ones) and `y` the \(n\) responses. The model is OLS
**with an intercept**, so the design matrix is \(A = [\,1 \mid X\,]\) with \(p = k + 1\) columns. Let
\(\hat y_{(i)}\) be the prediction for row \(i\) from the fit that never saw row \(i\). Return

$$\mathrm{LOOCV} = \frac1n \sum_{i=1}^{n} \big(y_i - \hat y_{(i)}\big)^2 .$$

```
loocv_mse(X: list, y: list) -> float
```

The definition asks for \(n\) regressions. You do not have that much time: \(n\) goes up to twelve thousand,
and a solution that refits for every row will not finish. All \(n\) leave-one-out errors can be recovered from
**one** fit on the full data. Find out how.

Two things you will need. The fitted values are linear in \(y\): \(\hat y = Hy\) with the **hat matrix**
\(H = A (A^\top A)^{-1} A^\top\). Its diagonal entries

$$h_{ii} = a_i^\top (A^\top A)^{-1} a_i \qquad (a_i^\top \text{ is row } i \text{ of } A)$$

are the **leverages**. They satisfy \(0 \le h_{ii} \le 1\), and \(h_{ii} = 1\) means the full fit passes exactly
through point \(i\) whatever \(y_i\) is.

Return `None` if any leverage is 1: without that row the remaining design is rank deficient and
\(\hat y_{(i)}\) is not defined. A useful question to start from: what would the full-data fit be if \(y_i\) were
replaced by \(\hat y_{(i)}\)?

### Example
```
loocv_mse([[0], [1], [2]], [0, 1, 0]) -> 3.0
```
Leave out \((0, 0)\): the line through the other two points is \(2 - x\), which predicts 2, a miss of \(-2\).
Leave out \((1, 1)\): the line is flat at 0, a miss of 1. Leave out \((2, 0)\): the line is \(y = x\), a miss of
\(-2\). Mean square: \((4 + 1 + 4)/3 = 3\). The in-sample mean squared residual of the full fit is only
\(0.22\).

```
loocv_mse([[1], [2], [3], [4], [5]], [2, 4, 5, 4, 5])  -> 1.456378      # in-sample: 0.48
loocv_mse([[0], [0], [0], [5]], [1, 2, 3, 10])         -> None          # the last point has leverage 1
```

### Follow-up: ridge
Do the same for ridge regression with a fixed penalty and **no intercept** (nothing is centred or
standardised): the fit on any set of rows is

$$\hat b = \arg\min_b \sum_{j} (y_j - x_j^\top b)^2 + \lambda \lVert b \rVert^2 = (X^\top X + \lambda I)^{-1} X^\top y,$$

with the sums running over the rows in the fit, and the same \(\lambda\) used for the full data and for every
leave-one-out fit.

```
loocv_ridge(X: list, y: list, lam: float) -> float
```

Again one fit must be enough. Return `None` if a leverage, now a diagonal entry of
\(X (X^\top X + \lambda I)^{-1} X^\top\), is 1 (that can only happen when \(\lambda = 0\)).

```
loocv_ridge([[1], [2], [3]], [2, 4, 6], 1.0) -> 0.384213
```
Leaving out the first row gives \(\hat b = (8 + 18)/(4 + 9 + 1) = 13/7\) and a miss of \(2 - 13/7 = 1/7\); the
other two misses are \(4/11\) and 1.

### Constraints
- `loocv_mse`: \(1 \le k \le 5\), \(p \le n \le 12000\), and \(A\) has full column rank.
- `loocv_ridge`: \(1 \le k \le 8\), \(2 \le n \le 6000\), \(\lambda \ge 0\). When \(\lambda = 0\), `X` has full
  column rank (so \(n \ge k\)); when \(\lambda > 0\) any shape is allowed, including \(k > n\).
- **Tolerance for "leverage is 1".** Treat \(h_{ii} \ge 1 - 10^{-9}\) as 1. The `None` tests have a leverage of
  exactly 1 (which floating point may report as \(1 \pm 10^{-15}\)); every other test has all leverages below
  0.99, and all designs are well conditioned.
- Numbers are checked to a relative tolerance of \(10^{-6}\).
- The whole test run has 10 seconds. The largest hidden tests have \(n = 12000\) (OLS) and \(n = 6000\) (ridge),
  where \(n\) separate refits take more than a minute in pure Python.

### What the interviewer is probing
- Do you know that OLS fitted values are a fixed linear map of \(y\), and what the diagonal of that map measures?
- Can you derive the deleted residual from the full-data residual, instead of quoting a formula or looping
  over refits?
- Do you see why the same argument covers ridge (any fit of the form \(\hat y = Sy\) that is a penalised least
  squares problem), and where it stops working?
- Can you connect leverage to practice: which points a regression cannot be checked on, and why in-sample error
  is most misleading exactly there?
