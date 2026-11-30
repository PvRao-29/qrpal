---
title: Lasso and the Soft Threshold
difficulty: Hard
order: 9
minutes: 30
tags: lasso, sparsity, coordinate descent
refs: MIT Quant Bible, §4.3 (Multivariate Regressions & Dimensionality Reduction)
---
Swap the squared penalty of ridge regression for an absolute-value penalty and something new happens: some
coefficients come out **exactly** zero. Work out why, starting with a single coefficient.

Derive closed forms for

$$S(z, \lambda) = \arg\min_{b}\; \tfrac12 (b - z)^2 + \lambda\,|b|
\qquad\text{and}\qquad
\hat b = \arg\min_{b}\; \tfrac12 \sum_{i} (y_i - x_i b)^2 + \lambda\,|b| ,$$

where \(b\) is a single number and \(\lambda \ge 0\).

```
soft_threshold(z: float, lam: float) -> float
lasso_1d(x: list, y: list, lam: float) -> float
```

If every \(x_i\) is zero, `lasso_1d` returns `0.0` (the fit does not depend on \(b\), so the penalty decides).

### Example
```
soft_threshold(3, 1)   -> 2.0
soft_threshold(-3, 1)  -> -2.0
soft_threshold(0.5, 1) -> 0.0

lasso_1d([1, 2, 3], [2, 4, 6], 7)  -> 1.5      # the least-squares slope is 2
lasso_1d([1, 2, 3], [2, 4, 6], 28) -> 0.0
```

### Follow-up: coordinate descent
With \(p\) predictors the lasso

$$\min_{b}\; \tfrac12 \lVert y - Xb \rVert^2 + \lambda \sum_{j} |b_j|$$

has no closed form, but in any one coordinate it is the problem you just solved. Cyclic coordinate descent
exploits that:

1. Start from \(b = (0, \dots, 0)\).
2. One **sweep** visits \(j = 0, 1, \dots, p-1\) in that order. At coordinate \(j\), hold every other coefficient at
   its **current** value (coefficients already updated in this sweep are used at their new values) and replace
   \(b_j\) by the exact minimiser of the objective over \(b_j\) alone.
3. If column \(j\) of \(X\) is all zeros, \(b_j\) stays `0.0`.

Return \(b\) after exactly `sweeps` sweeps (`sweeps = 0` returns all zeros). \(X\) is a list of \(n\) rows of \(p\)
numbers; there is no intercept and no standardisation.

```
lasso_cd(X: list, y: list, lam: float, sweeps: int) -> list
```

```
X = [[1, 0], [1, 1], [0, 1]]     y = [4, 5, 7]          # least squares gives [2, 5]

lasso_cd(X, y, 3, 1)   -> [3.0, 3.0]
lasso_cd(X, y, 3, 2)   -> [1.5, 3.75]
lasso_cd(X, y, 3, 100) -> [1.0, 4.0]       # settled
lasso_cd(X, y, 8, 100) -> [0.0, 2.0]       # the first predictor is dropped
lasso_cd(X, y, 12, 5)  -> [0.0, 0.0]
```

### Constraints
- \(1 \le n \le 12\), \(1 \le p \le 5\), \(\lambda \ge 0\), \(0 \le\) `sweeps` \(\le 500\).
- `soft_threshold` and `lasso_1d` are checked to a relative tolerance of \(10^{-9}\); `lasso_cd` to \(10^{-6}\)
  relative, \(10^{-9}\) absolute. A coefficient that should be zero must come back as (essentially) `0.0`.
- Note the factor \(\tfrac12\) on the squared error and the absence of any \(1/n\): both change what \(\lambda\) means.

### What the interviewer is probing
- Can you minimise a function with a kink: split into cases or use a subgradient, rather than "differentiate and
  set to zero"?
- Can you explain, from that one-line solution, why an absolute-value penalty produces exact zeros and a squared
  penalty never does?
- Do you see that each coordinate update is the one-predictor problem applied to a partial residual?
- Can you say how large \(\lambda\) must be before every coefficient is zero?
