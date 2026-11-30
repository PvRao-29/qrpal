---
title: Equal Risk Contributions
difficulty: Medium
order: 5
minutes: 25
tags: risk parity, risk contributions, newton's method
---
A **risk parity** portfolio is long-only and fully invested (\(w_i > 0\), \(\sum_i w_i = 1\)) and every asset
contributes the same share of its risk: with \(\sigma(w) = \sqrt{w^\top\Sigma w}\),

$$w_i\,(\Sigma w)_i = \frac{1}{n}\,w^\top\Sigma w \qquad \text{for every } i.$$

For more than two correlated assets there is no closed form. Find the weights numerically.

```
equal_risk_contribution(cov: list) -> list
```

You need a method that provably converges to the unique answer; a fixed-point iteration such as
\(w_i \leftarrow w_i \cdot (\text{target}/\text{contribution}_i)\) can oscillate. Hint: look for a strictly convex
function of \(y > 0\) whose stationarity condition is \(y_i(\Sigma y)_i = \text{constant}\), minimise it with
Newton's method (or exact coordinate descent), and rescale.

Conventions:
- `cov` is symmetric and positive definite, or singular only because some assets are exact copies of each other
  (equal rows and columns); the answer is then still unique, and copies get equal weights.
- The answer is checked weight by weight to a relative tolerance of \(10^{-8}\) (absolute \(10^{-12}\)): iterate
  until the risk contributions agree to about 12 significant digits.

### Example
```
equal_risk_contribution([[0.04, 0.006], [0.006, 0.09]])     -> [0.6, 0.4]
equal_risk_contribution([[0.04, 0.012, 0.0], [0.012, 0.09, 0.018], [0.0, 0.018, 0.0225]])
                                                            -> [0.358468, 0.198769, 0.442762]
```
In the second line each asset contributes \(w_i(\Sigma w)_i = 0.005995\) to the variance \(0.017985\).

### Follow-up: risk budgets
Instead of equal shares, asset \(i\) should carry a share \(b_i\) of the risk: \(w_i(\Sigma w)_i = b_i\,w^\top\Sigma w\).
`budgets` are positive numbers; normalise them to sum to 1 first.

```
risk_budget_weights(cov: list, budgets: list) -> list
```
```
risk_budget_weights([[0.04, 0], [0, 0.09]], [0.8, 0.2])     -> [0.75, 0.25]
```

### Constraints
- \(1 \le n \le 12\); budgets are at least \(10^{-4}\) after normalising.
- Some covariances are badly conditioned (correlations of 0.999) or have negative correlations.

### What the interviewer is probing
- Can you turn a system of nonlinear equations into the stationarity condition of a convex problem, and say
  why that gives existence and uniqueness?
- Do you know the closed-form cases (two assets, a diagonal covariance, a constant correlation) and how risk
  parity sits between minimum variance and equal weights?
- Can you implement a Newton step that stays inside the domain \(y > 0\), and know when it has converged?
