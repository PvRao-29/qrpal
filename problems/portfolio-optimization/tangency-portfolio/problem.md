---
title: The Tangency Portfolio
difficulty: Easy
order: 2
minutes: 10
tags: tangency portfolio, sharpe ratio, mean-variance
---
There are \(n\) risky assets with expected returns \(\mu\) (`mu`) and covariance \(\Sigma\) (`cov`), and cash
that earns the risk-free rate \(r_f\) (`rf`) with no risk. Write \(e = \mu - r_f\mathbf 1\) for the excess
returns. A position \(w\) in the risky assets (the rest of the capital in cash) has Sharpe ratio
\(e^\top w / \sqrt{w^\top\Sigma w}\). All numbers are per period; nothing is annualised.

Derive the highest Sharpe ratio any position can reach, and the fully invested portfolio that reaches it.

```
tangency(mu: list, cov: list, rf: float) -> dict
# {"weights": [...], "sharpe": float, "max_sharpe": float}
```

- `max_sharpe`: the largest Sharpe ratio over all positions \(w \ne 0\) (shorting and leverage allowed).
- `weights`: the vector \(\Sigma^{-1}e\) scaled so its entries sum to 1 (the **tangency portfolio**), and
  `sharpe`: the Sharpe ratio of that fully invested portfolio. Careful: scaling by a negative number reverses the
  sign of a Sharpe ratio.
- If the entries of \(\Sigma^{-1}e\) sum to zero (\(|\mathbf 1^\top\Sigma^{-1}e| \le 10^{-9}\,\lVert\Sigma^{-1}e\rVert_1\)),
  no fully invested portfolio is on that line: `weights` and `sharpe` are `None`, `max_sharpe` is still given.
- Return `None` (for the whole answer) when every excess return is zero (\(|\mu_i - r_f| \le 10^{-12}\) for all
  \(i\)), or when `cov` is not positive definite.

**Positive definite**: factor `cov` by Cholesky; if a number you are about to take the square root of is at or
below \(10^{-10}\) times the largest diagonal entry, `cov` is not positive definite. In the tests the covariance
is either comfortably positive definite or exactly singular (a repeated asset).

### Example
```
tangency([0.08, 0.10], [[0.04, 0], [0, 0.09]], 0.02)
  -> {"weights": [0.627907, 0.372093], "sharpe": 0.401386, "max_sharpe": 0.401386}
tangency([0.01, 0.0], [[0.04, 0], [0, 0.09]], 0.02)
  -> {"weights": [0.529412, 0.470588], "sharpe": -0.083333, "max_sharpe": 0.083333}
tangency([0.03, 0.01], [[0.04, 0], [0, 0.04]], 0.02)
  -> {"weights": None, "sharpe": None, "max_sharpe": 0.070711}
tangency([0.05, 0.05], [[0.04, 0.01], [0.01, 0.09]], 0.05)  -> None
```
In the first line the two assets have Sharpe ratios 0.3 and 0.267 on their own; together they reach 0.401. In
the second, both assets earn less than cash: the fully invested portfolio has a negative Sharpe ratio, and the
best position is to short it.

### Follow-up: the capital market line
An investor maximises \(r_f + e^\top w - \tfrac{\gamma}{2}w^\top\Sigma w\) over the risky position \(w\), holding
\(1 - \mathbf 1^\top w\) in cash (negative means borrowing), with risk aversion \(\gamma > 0\) (`risk_aversion`).
Return the risky weights, the cash weight, and the expected return and volatility of the whole position. Return
`None` when `cov` is not positive definite (zero excess returns are fine here: everything goes in cash).

```
cml_allocation(mu: list, cov: list, rf: float, risk_aversion: float) -> dict
# {"risky": [...], "cash": float, "mean": float, "vol": float}
```
```
cml_allocation([0.08, 0.10], [[0.04, 0], [0, 0.09]], 0.02, 4)
  -> {"risky": [0.375, 0.222222], "cash": 0.402778, "mean": 0.060278, "vol": 0.100347}
```

### Constraints
- \(1 \le n \le 10\); `cov` is exactly symmetric; \(\gamma > 0\).
- Floats are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you show, with Cauchy–Schwarz or a Lagrangian, that the maximum Sharpe ratio is \(\sqrt{e^\top\Sigma^{-1}e}\)
  and that every positive multiple of \(\Sigma^{-1}e\) attains it?
- Do you notice that normalising to a budget can flip the portfolio to the wrong side of the line?
- Do you see two-fund separation: every mean–variance investor holds the same risky mix, and risk aversion only
  sets the split with cash?
