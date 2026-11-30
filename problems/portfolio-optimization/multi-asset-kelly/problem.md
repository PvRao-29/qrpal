---
title: Growth-Optimal Portfolios and Fractional Kelly
difficulty: Medium
order: 12
minutes: 25
tags: kelly criterion, log utility, drawdown
---
Prices follow geometric Brownian motions, \(dS_i/S_i = \mu_i\,dt + dB_i\), where the vector \(dB\) has covariance
\(\Sigma\,dt\) (`cov`); cash earns the rate \(r_f\) (`rf`). You keep a constant fraction \(w_i\) of your wealth in
asset \(i\) (rebalancing continuously) and the rest, \(1 - \sum_i w_i\), in cash; leverage and shorting are
allowed. All rates are per unit of time (say per year).

The **growth rate** is the drift of \(\log W_t\): \(\log W_T \approx T \times\) growth rate for large \(T\).
Derive it, then the weights that maximise it (the **Kelly** portfolio), then the growth you keep when you hold
only a fraction \(f\) of the Kelly weights, as most practitioners do.

```
growth_rate(weights: list, mu: list, cov: list, rf: float) -> float
kelly_weights(mu: list, cov: list, rf: float) -> list
fractional_kelly_growth(mu: list, cov: list, rf: float, fraction: float) -> float
```

`kelly_weights` and `fractional_kelly_growth` return `None` when `cov` is not positive definite (Cholesky: a
number you are about to take the square root of at or below \(10^{-10}\) times the largest diagonal entry). In
the tests it is either comfortably positive definite or exactly singular.

### Example
```
growth_rate([1, 0], [0.08, 0.10], [[0.04, 0], [0, 0.09]], 0.02)          -> 0.06          # 0.08 - 0.04 / 2
kelly_weights([0.08, 0.10], [[0.04, 0], [0, 0.09]], 0.02)                -> [1.5, 0.888889]
fractional_kelly_growth([0.08, 0.10], [[0.04, 0], [0, 0.09]], 0.02, 1)   -> 0.100556
fractional_kelly_growth([0.08, 0.10], [[0.04, 0], [0, 0.09]], 0.02, 0.5) -> 0.080417
```
Half Kelly keeps three quarters of the excess growth (0.0604 of 0.0806) with half the volatility.

### Follow-up: how deep can it go?
Return the probability that wealth **ever** falls to `level` times its starting value (\(0 < \text{level} < 1\)),
over an infinite horizon, for the strategy that holds `fraction` times the Kelly weights. Two degenerate cases:
with no risky position (`fraction` = 0, or every \(|\mu_i - r_f| \le 10^{-12}\)) wealth grows at \(r_f\) for
sure, so the answer is 1 if \(r_f < 0\) and 0 otherwise. Return `None` when `cov` is not positive definite.

```
drawdown_probability(mu: list, cov: list, rf: float, fraction: float, level: float) -> float
```
```
drawdown_probability([0.08, 0.10], [[0.04, 0], [0, 0.09]], 0.0, 1.0, 0.5)   -> 0.5
drawdown_probability([0.08, 0.10], [[0.04, 0], [0, 0.09]], 0.0, 0.5, 0.5)   -> 0.125
```
With \(r_f = 0\) the answer does not depend on the assets at all. Find out why.

### Constraints
- \(1 \le n \le 10\); \(\text{fraction} \ge 0\); floats are checked to a relative tolerance of \(10^{-9}\)
  (absolute \(10^{-12}\)).

### What the interviewer is probing
- Do you apply Itô's lemma to \(\log W\) and get the \(-\tfrac12 w^\top\Sigma w\) term, and see that Kelly in
  continuous time is mean–variance with risk aversion 1?
- Can you express the growth of fractional Kelly in terms of the maximum Sharpe ratio, and say why over-betting
  is worse than under-betting?
- Can you compute a first-passage probability for Brownian motion with drift, and explain why traders use half
  Kelly?
