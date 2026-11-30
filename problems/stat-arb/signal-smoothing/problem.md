---
title: Smoothing Against Turnover
difficulty: Medium
order: 14
minutes: 25
tags: ema, turnover, signal evaluation
---
A signal that changes a lot from day to day makes you trade a lot. Smoothing it with an exponential moving average
cuts turnover, but the smoothed signal is partly stale, so it predicts returns less well. Work out the trade-off
exactly for the simplest signal.

**Model.** The signal is a stationary AR(1) with unit variance, \(s_t = \rho\,s_{t-1} + \varepsilon_t\) (\(|\rho| < 1\)).
Returns are \(r_{t+1} = \mathrm{ic}\cdot s_t + u_{t+1}\), with \(u\) independent of the signal's whole history, so the
raw signal's IC is \(\mathrm{corr}(s_t, r_{t+1})\). The smoothed signal is

$$e_t = \lambda\,e_{t-1} + (1 - \lambda)\,s_t, \qquad 0 \le \lambda < 1,$$

run long enough to be stationary. You hold a position proportional to the **standardised** signal (divided by its
standard deviation), and measure turnover by the standard deviation of the position's daily change.

```
ema_ic_retained(rho: float, lam: float) -> float      # corr(e_t, r_{t+1}) / corr(s_t, r_{t+1})
ema_autocorr(rho: float, lam: float) -> float         # corr(e_t, e_{t-1})
ema_turnover_ratio(rho: float, lam: float) -> float   # turnover of the smoothed position / turnover of the raw one
```

### Example
```
ema_ic_retained(0.5, 0.5)      -> 0.8944271909999159     # sqrt(0.8)
ema_autocorr(0.5, 0.5)         -> 0.8
ema_turnover_ratio(0.5, 0.5)   -> 0.6324555320336759     # sqrt(0.4)
```

Smoothing a moderately persistent signal with \(\lambda = 0.5\) keeps 89% of its IC and cuts turnover by 37%.

### Follow-up: a turnover budget
Return the \(\lambda \in [0, 1)\) that brings the turnover ratio down to exactly `ratio`, or `None` if no such
\(\lambda\) exists.

```
lambda_for_turnover(rho: float, ratio: float) -> float

lambda_for_turnover(0.0, 0.5)   -> 0.75
```

### Constraints
- \(-0.8 \le \rho \le 0.999\), \(0 \le \lambda \le 0.999\), \(0 < \) `ratio` \(\le 1.2\).
- Checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you compute covariances of an EMA of an AR(1) (geometric double sums, or a recursion for the variance)?
- Do you see that the IC lost depends on \(\lambda\rho\) and that persistent signals lose little IC for a lot of
  turnover saved?
- Do you measure turnover on the standardised signal (otherwise smoothing "reduces turnover" just by shrinking the
  signal)?
