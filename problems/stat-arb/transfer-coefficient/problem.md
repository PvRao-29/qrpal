---
title: The Transfer Coefficient
difficulty: Medium
order: 16
minutes: 25
tags: fundamental law, transfer coefficient, kkt
---
Alphas are forecasts; a portfolio is what you actually hold. The **fundamental law of active management** says how
good the best portfolio built on your forecasts can be, and the **transfer coefficient** says how much of that a
constrained portfolio keeps.

Work with active (benchmark-relative) positions and independent residual risks: stock \(i\) has alpha \(a_i\)
(expected active return), residual volatility \(\sigma_i\), and active weight \(w_i\). The portfolio's expected active
return is \(\sum_i w_ia_i\) and its active risk \(\sqrt{\sum_i w_i^2\sigma_i^2}\).

```
ex_ante_ir(alphas: list, vols: list, weights: list) -> float
transfer_coefficient(alphas: list, vols: list, weights: list) -> float
```

- `ex_ante_ir`: expected active return over active risk. `None` if the risk is zero.
- `transfer_coefficient`: the ratio of `ex_ante_ir(weights)` to the **largest** ex-ante IR any weights could have
  for these alphas and vols. `None` if either is zero. (Work out what the largest IR is, and show that the ratio is a
  correlation-like quantity between "risk taken" and "alpha per unit risk".)

### Example
```
transfer_coefficient([1, 0, -1], [1, 1, 1], [1, 1, -1])    -> 0.816496580927726      # 2 / sqrt(6)
ex_ante_ir([0.005, -0.01, 0.015, -0.02], [0.1, 0.2, 0.3, 0.4], [0.5, -0.25, 0.1667, -0.125])   # weights a / s^2
                                                            -> 0.1                     # = IC sqrt(N): 0.05 * 2
```

In the second line the alphas are \(a_i = \mathrm{IC}\cdot\sigma_i\cdot z_i\) with \(\mathrm{IC} = 0.05\) and scores
\(z = (1, -1, 1, -1)\), and the weights are proportional to \(a_i/\sigma_i^2\).

### Follow-up: what a long-only mandate costs
A long-only fund can't hold less than zero of a stock, so its active weight in stock \(i\) is at least \(-b_i\), where
\(b_i\) is the stock's benchmark weight, and active weights sum to zero. Return the weights that maximise

$$\sum_i w_ia_i - \frac{\gamma}{2}\sum_i w_i^2\sigma_i^2 \quad\text{subject to}\quad \sum_i w_i = 0,\ \ w_i \ge -b_i .$$

```
long_only_active(alphas: list, vols: list, bench: list, risk_aversion: float) -> list

long_only_active([0.02, 0.01, -0.03], [0.2, 0.2, 0.2], [0.05, 0.05, 0.02], 10)   -> [0.0225, -0.0025, -0.02]
```

If every \(b_i\) is 0 the only feasible book is all zeros.

### Constraints
- \(N \le 60\), vols between 0.1 and 0.5, \(\gamma > 0\), benchmark weights \(\ge 0\), at most 6 decimals.
- Checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you show that the best IR is \(\sqrt{\sum a_i^2/\sigma_i^2}\), and that it equals \(\mathrm{IC}\sqrt N\) when alphas are
  built as IC times volatility times score (the fundamental law)?
- Do you see the transfer coefficient as a cosine, so that \(\mathrm{IR} = \mathrm{TC}\cdot\mathrm{IC}\sqrt N\) exactly
  in this model?
- Can you solve a QP with bounds by its KKT conditions (a water-filling solution), and explain why long-only funds
  have low transfer coefficients?
