---
title: Choosing a Penalty by Cross-Validation
difficulty: Medium
order: 6
minutes: 25
tags: cross-validation, model selection, ridge
refs: Palomar, Backtesting Portfolios (k-fold Cross-Validation backtesting; vanilla backtesting: training, cross-validation and test data); Max Dama on Automated Trading, §4.9 (Machine Learning) and §5.4 (Optimization); MIT Quant Bible, §4.3 (ridge regression)
---
The best amount of shrinkage depends on the truth you are trying to estimate, so it cannot be computed from a
formula. It is estimated instead: hold some rows out, fit on the rest, and see how well the held-out rows are
predicted. K-fold cross-validation does this \(k\) times so that every row is held out exactly once.

**Folds.** Cut the row indices \(0, 1, \dots, n-1\) into \(k\) contiguous blocks, in order. Sizes differ by at most
one: the first \(n \bmod k\) folds hold \(\lfloor n/k \rfloor + 1\) rows and the rest hold \(\lfloor n/k \rfloor\).
Return each fold as a half-open pair `[start, end]` (start included, end excluded).

```
kfold_indices(n: int, k: int) -> list
```

**Cross-validated error of ridge.** For each fold in turn:

1. **Train** on every row *outside* the fold: find the \(b\) minimising
   \(\sum_{i \in \text{train}} (y_i - x_i^\top b)^2 + \lambda \lVert b \rVert^2\). This is the ridge of this topic's
   *Ridge Regression by Hand*: sum of squares, no intercept, nothing centred or standardised.
2. **Test** on the rows *inside* the fold: the fold's score is the mean of \((y_i - x_i^\top b)^2\) over its rows.

Return the plain average of the \(k\) fold scores. Every fold counts equally, even when the folds differ in size.

```
cv_mse_ridge(X: list, y: list, lam: float, k: int) -> float
```

### Example
```
kfold_indices(10, 3) -> [[0, 4], [4, 7], [7, 10]]
kfold_indices(5, 5)  -> [[0, 1], [1, 2], [2, 3], [3, 4], [4, 5]]      # leave-one-out

X = [[1], [2], [3], [4]]      y = [2, 4, 3, 4]      k = 2

cv_mse_ridge(X, y, 0, 2)  -> 7.5
cv_mse_ridge(X, y, 5, 2)  -> 1.701389
cv_mse_ridge(X, y, 25, 2) -> 5.590278
```
For \(\lambda = 0\): fold 1 trains on rows 2 and 3, giving \(b = 1\), and misses rows 0 and 1 by 1 and 2 (score 2.5).
Fold 2 trains on rows 0 and 1, giving \(b = 2\), and misses rows 2 and 3 by 3 and 4 (score 12.5). The average is 7.5.

### Follow-up: pick the penalty
Given a list of candidate penalties `lams`, return the one with the smallest cross-validated error. If several
candidates tie exactly, return the **largest** of them: with nothing to choose between two models, take the
simpler (more heavily shrunk) one.

```
best_lambda(X: list, y: list, lams: list, k: int) -> float
```

The minimum of a noisy curve is itself noisy, and the usual remedy leans the same way. For each candidate
\(\lambda\), let \(e_1(\lambda), \dots, e_k(\lambda)\) be the fold scores, \(m(\lambda)\) their mean (what
`cv_mse_ridge` returns) and

$$\mathrm{se}(\lambda) = \frac{s(\lambda)}{\sqrt{k}}, \qquad
s(\lambda)^2 = \frac{1}{k-1} \sum_{f=1}^{k} \big(e_f(\lambda) - m(\lambda)\big)^2 .$$

The **one-standard-error rule** returns the largest candidate \(\lambda\) with
\(m(\lambda) \le m(\hat\lambda) + \mathrm{se}(\hat\lambda)\), where \(\hat\lambda\) is the answer of `best_lambda`.

```
one_se_lambda(X: list, y: list, lams: list, k: int) -> float
```

```
best_lambda(X, y, [0, 5, 10, 25], 2)   -> 5
one_se_lambda(X, y, [0, 5, 10, 25], 2) -> 10      # m(5) + se(5) = 3.402778, and m(10) = 2.760771 is under it
```

### Constraints
- \(2 \le k \le n \le 40\), \(1 \le p \le 4\), \(\lambda \ge 0\). `lams` holds between 1 and 20 distinct candidates, in
  any order.
- Whenever \(\lambda = 0\) is used, every training set has full column rank. For \(\lambda > 0\) the ridge system
  always has a unique solution.
- Rows are used in the order given. Do not shuffle.
- Numbers are checked to a relative tolerance of \(10^{-9}\): solve each ridge system directly. In the hidden
  tests no two candidates are close enough for rounding to change which one is selected.

### What the interviewer is probing
- Is anything fitted on a held-out row? (The coefficients are the obvious part. Scaling, feature selection and
  the penalty itself are the parts people get wrong.)
- Why lean towards the larger penalty when the scores cannot separate two candidates?
- Is the cross-validated error of the *selected* penalty an honest estimate of future error?
- K-fold treats the rows as exchangeable. What breaks when they are consecutive days, and what do you use then?
