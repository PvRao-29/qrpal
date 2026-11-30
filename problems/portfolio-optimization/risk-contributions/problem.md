---
title: Who Carries the Risk
difficulty: Easy
order: 1
minutes: 10
tags: risk contributions, euler allocation, portfolio variance
---
A portfolio holds weights \(w\) (`weights`) in \(n\) assets with covariance matrix \(\Sigma\) (`cov`, an
\(n \times n\) list of rows). Its volatility is \(\sigma(w) = \sqrt{w^\top \Sigma w}\). A risk report splits
\(\sigma\) across the positions. Return three lists, one entry per asset:

- **marginal** contribution \(\partial\sigma / \partial w_i\): how fast the volatility moves per unit of extra
  weight in asset \(i\);
- **component** contribution \(w_i\,\partial\sigma/\partial w_i\);
- **percent** contribution, the component divided by \(\sigma\).

Show (and use) that the components add up to \(\sigma\) exactly.

```
risk_contributions(weights: list, cov: list) -> dict
# {"vol": float, "marginal": [...], "component": [...], "percent": [...]}
```

Conventions:
- Weights are any real numbers: they need not sum to 1, and a negative weight is a short.
- `cov` is symmetric positive **semi**definite; it may be singular (two identical assets).
- Return `None` when the portfolio has no risk, which here means
  \(w^\top\Sigma w \le 10^{-14}\,\big(\sum_i |w_i|\sqrt{\Sigma_{ii}}\big)^2\) (the bracket is the variance the
  portfolio would have if every correlation were +1). This covers all-zero weights and exact hedges. The tests
  are clear-cut: the ratio is either 0 up to rounding or above \(10^{-4}\).

### Example
```
risk_contributions([0.6, 0.4], [[0.01, 0], [0, 0.04]])
  -> {"vol": 0.1, "marginal": [0.06, 0.16], "component": [0.036, 0.064], "percent": [0.36, 0.64]}
risk_contributions([2], [[0.04]])
  -> {"vol": 0.4, "marginal": [0.2], "component": [0.4], "percent": [1.0]}
risk_contributions([1, -1], [[1, 1], [1, 1]])  -> None        # long and short the same asset
```
In the first line 60% of the capital carries only 36% of the risk.

### Follow-up: what if you closed one position?
The component contribution is a first-order quantity. The **incremental** risk of asset \(i\) is the exact
change: \(\sigma(w) - \sigma(w^{(i)})\), where \(w^{(i)}\) is \(w\) with \(w_i\) set to 0 and every other weight
unchanged. Return the list of incremental risks (always defined; it is 0 for a zero weight).

```
incremental_risk(weights: list, cov: list) -> list
```
```
incremental_risk([0.6, 0.4], [[0.01, 0], [0, 0.04]])   -> [0.02, 0.04]
```
The incremental risks add up to 0.06, not to \(\sigma = 0.1\).

### Constraints
- \(1 \le n \le 30\).
- Floats are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)), element by element.

### What the interviewer is probing
- Can you differentiate \(\sqrt{w^\top\Sigma w}\) and see that it is homogeneous of degree one, so Euler's theorem
  makes the components add up to the total?
- Do you read a percent contribution correctly when it is negative (a hedge) or above 100%?
- Do you know the difference between a marginal, a component and an incremental number, and which one a
  risk manager means when they say "this position is 40% of our risk"?
