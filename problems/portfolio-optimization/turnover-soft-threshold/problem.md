---
title: Turnover Penalty and the Soft Threshold
difficulty: Medium
order: 9
minutes: 25
tags: turnover, lasso, coordinate descent
---
You hold weights \(w^0\) (`w0`) in \(n\) assets and have new forecasts \(\mu\) (`mu`) and a covariance \(\Sigma\).
Every unit traded costs \(\lambda\) (`lam` \(\ge 0\)), so you choose the new weights by

$$\max_w\; \mu^\top w - \frac{\gamma}{2}\,w^\top\Sigma w - \lambda\sum_{i=1}^n |w_i - w^0_i| ,$$

with \(\gamma > 0\) (`gamma`). There is no budget constraint (cash absorbs the difference) and shorting is
allowed. The penalty is an L1 norm of the trade, as in the lasso, and it has the same effect: many assets are
not traded at all.

**Uncorrelated assets.** When \(\Sigma\) is diagonal (variances \(\sigma_i^2\), `variances`), the problem splits
into \(n\) one-dimensional ones. Solve them in closed form.

**No-trade threshold.** For a general \(\Sigma\), return the smallest \(\lambda\) at which keeping \(w^0\)
unchanged is optimal.

```
rebalance_diagonal(w0: list, mu: list, variances: list, gamma: float, lam: float) -> list
no_trade_threshold(w0: list, mu: list, cov: list, gamma: float) -> float
```

### Example
```
rebalance_diagonal([0, 0], [0.05, 0.02], [0.04, 0.04], 2.5, 0.03)   -> [0.2, 0.0]
```
Without costs the targets are \(\mu_i/(\gamma\sigma_i^2) = 0.5\) and \(0.2\). The penalty moves each target
towards where you are by \(\lambda/(\gamma\sigma_i^2) = 0.3\), and not past it.

```
cov = [[0.04, 0.018, 0.0], [0.018, 0.0225, -0.006], [0.0, -0.006, 0.01]]
no_trade_threshold([0.2, 0.3, 0.1], [0.06, 0.03, 0.02], cov, 3)    -> 0.0224
```

### Part 2: correlated assets
With a full covariance the coordinates interact, and there is no closed form. Solve it by **coordinate
descent**: with all other weights fixed, the best \(w_i\) is a one-dimensional problem of the kind you just
solved; cycle through the coordinates until nothing moves.

```
rebalance_l1(w0: list, mu: list, cov: list, gamma: float, lam: float) -> list
```
```
rebalance_l1([0.2, 0.3, 0.1], [0.06, 0.03, 0.02], cov, 3, 0.01)    -> [0.281667, 0.3, 0.513333]
rebalance_l1([0.2, 0.3, 0.1], [0.06, 0.03, 0.02], cov, 3, 0.03)    -> [0.2, 0.3, 0.1]     # above the threshold
```

### Constraints
- \(1 \le n \le 6\) for `rebalance_l1` (up to 50 for the others); `cov` is positive definite with smallest
  eigenvalue at least \(10^{-3}\) times its largest.
- Weights are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-11}\)), so run the descent until the
  sweeps stop changing anything at that level.

### What the interviewer is probing
- Can you minimise a one-dimensional quadratic plus an absolute value and recognise the soft-threshold operator?
- Do you see the analogy with the lasso (a trade is a coefficient; \(\lambda_{\max}\) is the no-trade threshold)?
- Can you explain why coordinate descent works here (separable non-smooth part) and when it is slow?
