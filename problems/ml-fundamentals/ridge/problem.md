---
title: Ridge Regression by Hand
difficulty: Medium
order: 2
minutes: 25
tags: ridge, regularisation, linear algebra
refs: MIT Quant Bible, §4.3 (Multivariate Regressions & Dimensionality Reduction); Kolter & Do, Linear Algebra Review, §3.11 (positive semidefinite matrices) and §4.4 (least squares)
---
You have a design matrix \(X\) with \(n\) rows and \(p\) columns (a list of \(n\) rows, each a list of \(p\)
numbers) and a target vector \(y\). Least squares becomes unstable when columns are close to collinear and has no
unique answer when \(p > n\). Ridge regression repairs this by charging for large coefficients:

$$\hat b(\lambda) \;=\; \arg\min_{b}\; \lVert y - Xb \rVert^2 + \lambda\,\lVert b \rVert^2 .$$

Derive the minimiser and return it as a list of \(p\) numbers.

```
ridge(X: list, y: list, lam: float) -> list
```

Conventions (they change the numbers, so they are fixed here):
- The loss is the **sum** of squared residuals, with no factor of \(1/2\) or \(1/n\). The penalty is
  \(\lambda \sum_j b_j^2\).
- **No intercept** is added and nothing is centred or standardised. Use \(X\) exactly as given. If \(X\) happens to
  contain a column of ones, its coefficient is penalised like any other.
- \(\lambda \ge 0\). With \(\lambda = 0\) this is ordinary least squares; tests with \(\lambda = 0\) always have
  full column rank.

### Example
```
X = [[1, 0], [1, 1], [1, 2]]      y = [1, 2, 4]

ridge(X, y, 0) -> [0.833333, 1.5]         # ordinary least squares
ridge(X, y, 1) -> [0.8, 1.266667]
ridge([[1], [2], [3]], [2, 4, 6], 14) -> [1.0]     # the OLS slope would be 2
```

### Follow-up: effective degrees of freedom
The ridge fitted values \(\hat y = X \hat b(\lambda)\) are a linear function of \(y\): there is a matrix
\(H_\lambda\), depending only on \(X\) and \(\lambda\), with \(\hat y = H_\lambda\, y\). Least squares spends one
degree of freedom per column; ridge spends fewer. Return the effective degrees of freedom

$$\mathrm{df}(\lambda) = \operatorname{trace}(H_\lambda) = \sum_{i=1}^{n} \frac{\partial \hat y_i}{\partial y_i} .$$

```
ridge_df(X: list, lam: float) -> float
```

```
ridge_df(X, 0) -> 2.0
ridge_df(X, 1) -> 1.333333
```

### Constraints
- \(1 \le n \le 12\), \(1 \le p \le 5\), \(\lambda \ge 0\). \(p\) may exceed \(n\), and columns may repeat, whenever
  \(\lambda > 0\). With \(\lambda = 0\) (in either function) \(X\) has full column rank.
- Answers are checked to a relative tolerance of \(10^{-9}\): solve the linear system directly (elimination or
  Cholesky). Iterating until "close enough" will not be.

### What the interviewer is probing
- Can you go from the objective to a linear system for \(b\), and say why that system always has exactly one
  solution when \(\lambda > 0\)?
- Do you know what the penalty does geometrically: which directions of \(X\) are shrunk most, and why that tames
  collinearity?
- Can you predict the answer for orthonormal columns, a duplicated column, or \(p > n\) without running anything?
- Are you aware of the conventions (intercept, scaling of columns, sum vs mean loss) that silently change \(\lambda\)?
