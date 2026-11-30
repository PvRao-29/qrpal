---
title: Minimum-Variance Portfolio
difficulty: Hard
order: 14
minutes: 40
tags: portfolio, lagrange multipliers, cholesky
refs: Zhou, ch. 6.4 (Portfolio optimization), ch. 3.4 (Lagrange multipliers); Max Dama on Automated Trading, §6.2 (two-strategy mean-variance, estimating and regularising the covariance matrix), §6.5 (the Markowitz objective); Kolter & Do, Linear Algebra Review, §4.3 (gradient of a quadratic form), §4.6 (an equality-constrained optimisation solved with a Lagrangian)
---
You hold \(n\) assets with covariance matrix \(\Sigma\) (`cov`, an \(n \times n\) list of rows). A portfolio is a
vector of weights \(w\) that add up to 1. Weights may be negative (a short position) or larger than 1. The
variance of the portfolio's return is \(w^\top \Sigma w\).

Find the portfolio with the smallest variance.

```
min_variance_weights(cov: list) -> list      # None if cov is not positive definite
```

Derive the answer with a Lagrange multiplier for the constraint \(\sum_i w_i = 1\). It will involve
\(\Sigma^{-1}\) applied to a vector: compute that by **solving a linear system**, not by forming the inverse.

### Example
```
min_variance_weights([[1, 0], [0, 4]])                 -> [0.8, 0.2]
min_variance_weights([[0.04, 0.006], [0.006, 0.09]])   -> [0.711864, 0.288136]     # vols 20% and 30%, correlation 0.1
min_variance_weights([[1, 1.8], [1.8, 4]])             -> [1.571429, -0.571429]    # correlation 0.9: short the riskier one
min_variance_weights([[1, 1], [1, 1]])                 -> None
```

### Follow-up: a return target, and the best risk-adjusted portfolio
Now each asset also has an expected return, the list `mu`.

```
efficient_weights(cov: list, mu: list, target: float) -> list
tangency_weights(cov: list, mu: list) -> list
```

- `efficient_weights` returns the portfolio of least variance among those with \(\sum_i w_i = 1\) **and**
  expected return \(\mu^\top w = \texttt{target}\). Two constraints, two multipliers. Return `None` if every
  entry of `mu` is the same number (the return constraint is then either redundant or impossible).
- `tangency_weights` returns the vector \(\Sigma^{-1}\mu\) divided by the sum of its entries. Read `mu` as
  returns in excess of the risk-free rate: when that sum is positive, this is the fully invested portfolio with
  the highest ratio of expected return to standard deviation (the highest Sharpe ratio). Return `None` if the
  sum is zero.

```
efficient_weights([[1, 0, 0], [0, 1, 0], [0, 0, 1]], [1, 2, 3], 2)     -> [0.333333, 0.333333, 0.333333]
efficient_weights([[1, 0, 0], [0, 1, 0], [0, 0, 1]], [1, 2, 3], 2.5)   -> [0.083333, 0.333333, 0.583333]
tangency_weights([[1, 0, 0], [0, 1, 0], [0, 0, 1]], [1, 2, 3])         -> [0.166667, 0.333333, 0.5]
tangency_weights([[1, 0], [0, 1]], [1, -1])                            -> None
```

### Constraints and conventions
- \(1 \le n \le 8\). `cov` is exactly symmetric. All three functions return `None` when `cov` is not positive
  definite, whatever the other arguments.
- **Positive definite.** Factor `cov` by Cholesky; if a number you are about to take the square root of is below
  \(10^{-9}\), `cov` is not positive definite. The tests are clear-cut: the smallest eigenvalue of `cov` is either
  at least \(10^{-3}\), or it is at most zero (zero up to rounding, or below \(-10^{-3}\)).
- **Equal returns.** `mu` counts as constant when its largest and smallest entries differ by less than
  \(10^{-12}\). In the tests they are either exactly equal or differ by at least 0.005.
- **Zero sum.** In `tangency_weights` the sum of the entries of \(\Sigma^{-1}\mu\) counts as zero when it is below
  \(10^{-9}\) in absolute value. In the tests it is either below \(10^{-12}\) or at least 0.01 in absolute value.
- Each weight is checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) near zero).

### What the interviewer is probing
- Can you set up and solve a constrained quadratic minimisation with Lagrange multipliers, and state the
  first-order condition in words (every asset has the same covariance with the optimal portfolio)?
- With two constraints, do you reduce the problem to a \(2 \times 2\) system in three scalars instead of solving
  a large system blindly?
- Do you know why the answer is dangerous to use with an estimated covariance matrix, and what people do about
  it?
