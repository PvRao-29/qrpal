---
title: The 1/√N Law of Discrete Hedging
difficulty: Medium
order: 13
minutes: 25
tags: hedging error, delta hedging, lognormal
---
Black–Scholes assumes you hedge continuously. You can't: you rebalance \(N\) times, and between rebalances your
hedge is stale. The resulting hedging error has mean zero but a standard deviation that shrinks only like
\(1/\sqrt N\): halving it costs four times as many trades. Here is a model where that law is exact, not asymptotic.

The stock follows \(dS = \sigma S\,dW\): zero interest rate, no dividends, and the real-world drift is also zero,
so real-world and risk-neutral expectations agree. A **power contract** pays \(S_T^2\) at \(T\). Its price and delta
at time \(t\) are

$$V(t, S) = S^2e^{\sigma^2(T - t)},\qquad \Delta(t, S) = 2Se^{\sigma^2(T - t)}.$$

You sell the contract at \(V(0, S_0)\) and hold \(\Delta(t_i, S_i)\) shares over \([t_i, t_{i+1}]\), \(t_i = iT/N\),
\(i = 0, \dots, N - 1\), with cash at zero rate. The **hedging error** is what you have at \(T\) minus what you owe:

$$H = V(0, S_0) + \sum_{i=0}^{N-1}\Delta(t_i, S_i)(S_{i+1} - S_i) - S_N^2.$$

```
hedge_error(path: list, sigma: float, T: float) -> float          # H along a given path S_0, ..., S_N
hedge_error_sd(S0: float, sigma: float, T: float, N: int) -> float  # the exact standard deviation of H
```

### Example
```
hedge_error([100, 110], 0.2, 1)          -> 389.72929...   # one rebalance, one 10% move
hedge_error_sd(100, 0.2, 1, 1)           -> 624.98039...
hedge_error_sd(100, 0.2, 1, 100)         -> 61.324913...   # about ten times smaller
hedge_error_sd(100, 0.2, 1, 10000)       -> 6.1312777...
```

### Follow-up: how many rebalances?
```
steps_needed(S0: float, sigma: float, T: float, target: float) -> int
```
Return the smallest \(N \ge 1\) with `hedge_error_sd(S0, sigma, T, N)` \(\le\) `target`.
```
steps_needed(100, 0.2, 1, 62.0)      -> 98
```

### Constraints
- \(1 \le N \le 10^7\), \(1 \le S_0 \le 10^4\), \(0.01 \le \sigma \le 1\), \(0.01 \le T \le 5\); answers of `steps_needed`
  are at most 5000. Paths have up to 1000 steps.
- Answers are compared with a relative tolerance of \(10^{-9}\) (and an absolute tolerance of \(10^{-9}\) for
  `hedge_error`). At \(N = 10^7\) and \(\sigma = 0.01\) the variance is about \(10^{-17}\) of the terms it is built from:
  rearrange before you subtract.

### What the interviewer is probing
- Can you write the hedging error as a sum of one-step errors, and see that they are uncorrelated (each has
  conditional mean zero), so variances add?
- Can you compute the one-step variance from lognormal moments, and see where \(1/\sqrt N\) comes from?
- Do you spot the catastrophic cancellation in the one-step variance, and fix it with `expm1`?
