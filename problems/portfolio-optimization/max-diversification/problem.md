---
title: Maximum Diversification
difficulty: Medium
order: 10
minutes: 25
tags: maximum diversification, diversification, kkt
---
The **diversification ratio** of a portfolio is its weighted average volatility divided by its volatility:

$$\text{DR}(w) = \frac{\sum_i w_i\sigma_i}{\sqrt{w^\top\Sigma w}}, \qquad \sigma_i = \sqrt{\Sigma_{ii}} .$$

It is 1 for a single asset and grows as correlations bring the portfolio's volatility below the average of its
parts. Find the long-only, fully invested portfolio (\(w_i \ge 0\), \(\sum_i w_i = 1\)) with the largest
diversification ratio.

```
max_diversification(cov: list) -> list
```

The ratio is not a quadratic, but a change of variables turns the problem into one you have solved before.
`cov` is positive definite, so the answer is unique.

### Example
```
max_diversification([[0.04, 0.006], [0.006, 0.09]])                 -> [0.6, 0.4]
max_diversification([[0.04, 0.012, 0.035], [0.012, 0.09, 0.0525], [0.035, 0.0525, 0.0625]])
                                                                    -> [0.6, 0.4, 0.0]
```
In the second line the third asset has correlation 0.7 with both others (which have correlation 0.2 with each
other), and it is left out entirely.

### Follow-up: what makes the optimum special
Return the diversification ratio of any portfolio, and the correlation of each asset's return with the
portfolio's return. Then look at both at the optimum: what do the held assets have in common, and how do the
assets left out differ? Both return `None` when the portfolio has no risk:
\(w^\top\Sigma w \le 10^{-14}\big(\sum_i |w_i|\sigma_i\big)^2\). Weights here may be any real numbers.

```
diversification_ratio(weights: list, cov: list) -> float
portfolio_correlations(weights: list, cov: list) -> list
```
```
diversification_ratio([0.6, 0.4, 0.0], cov3)       -> 1.290994          # cov3: the 3 x 3 matrix above
portfolio_correlations([0.6, 0.4, 0.0], cov3)      -> [0.774597, 0.774597, 0.903696]
```

### Constraints
- \(1 \le n \le 8\); `cov` is exactly symmetric with smallest correlation-matrix eigenvalue at least \(10^{-3}\).
- Weights are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-11}\)), the follow-up to
  \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you turn the maximisation of a ratio into a quadratic programme by a change of variables (scale
  invariance again)?
- Do you recognise the result: the long-only minimum-variance portfolio of the correlation matrix, rescaled by
  inverse volatility?
- Can you derive the "equal correlation with the portfolio" property from the KKT conditions, and say how this
  portfolio relates to minimum variance, risk parity and inverse volatility?
