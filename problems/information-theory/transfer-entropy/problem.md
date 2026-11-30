---
title: Transfer Entropy and Lead-Lag
difficulty: Hard
order: 10
minutes: 40
tags: transfer entropy, lead-lag, conditional mutual information, plug-in estimator
---
Does one market lead another? Correlating today's \(x\) with tomorrow's \(y\) is not enough: \(y\) may simply be
predictable from its own past. **Transfer entropy** asks how much the recent past of \(x\) tells you about the next
value of \(y\) **beyond** what the past of \(y\) already tells you:

$$\mathrm{TE}_{X \to Y} = I\big(Y_{t+1};\, X_t^{(l)} \,\big|\, Y_t^{(k)}\big)
= \sum p\big(y_{t+1}, y_t^{(k)}, x_t^{(l)}\big)\log_2\frac{p\big(y_{t+1} \mid y_t^{(k)}, x_t^{(l)}\big)}{p\big(y_{t+1} \mid y_t^{(k)}\big)},$$

in **bits**, where \(y_t^{(k)} = (y_{t-k+1}, \dots, y_t)\) is the target's last \(k\) values and
\(x_t^{(l)} = (x_{t-l+1}, \dots, x_t)\) the source's last \(l\) values.

You are given two discretised series `x` and `y` of the same length \(n\) (integer symbols: signs of returns,
order-flow buckets). Use the **plug-in** estimate with these conventions: the samples are the times
\(t = \max(k, l) - 1, \dots, n - 2\) (so \(N = n - \max(k, l)\) samples, each with a full history and a next value),
and every probability above is the empirical frequency over those \(N\) samples. Return `None` if \(N < 1\).

- `transfer_entropy(x, y, k, l)`: \(\mathrm{TE}_{X \to Y}\).
- `lead_lag(x, y, k)`: `transfer_entropy(x, y, k, k) - transfer_entropy(y, x, k, k)`; positive means information
  flows mostly from \(x\) to \(y\).

```
transfer_entropy(x: list, y: list, k: int, l: int) -> float
lead_lag(x: list, y: list, k: int) -> float
```

### Example
```
transfer_entropy([0, 1, 1, 0], [0, 0, 1, 1], 1, 1)                -> 0.6666667
transfer_entropy([1, 1, 1, 1, 1, 1], [0, 1, 0, 1, 1, 0], 1, 1)    -> 0.0
transfer_entropy([0, 1], [1, 0], 2, 1)                            -> None
```
In the first example \(y_{t+1} = x_t\). The samples \((y_{t+1}, y_t, x_t)\) are \((0, 0, 0)\), \((1, 0, 1)\) and
\((1, 1, 1)\): after \(y_t = 0\) the next value is unpredictable from \(y\) alone, and \(x_t\) settles it.

### Follow-up: the Gaussian case, exactly
Let \(Z_t = (X_t, Y_t)\) follow a stationary Gaussian VAR(1), \(Z_{t+1} = A Z_t + \varepsilon_{t+1}\) with
\(\varepsilon \sim N(0, Q)\) independent over time (`A` and `Q` are \(2 \times 2\) lists of rows, `A[1][0]` is the effect of
\(X_t\) on \(Y_{t+1}\), \(Q\) is positive definite and may have off-diagonal terms). With one lag each (\(k = l = 1\)),
return the exact \([\mathrm{TE}_{X \to Y}, \mathrm{TE}_{Y \to X}]\) in bits. For Gaussian variables the conditional mutual
information is half the log of a ratio of conditional variances; work out which ones, starting from the
stationary covariance of \(Z\).

```
gaussian_transfer_entropy(A: list, Q: list) -> list
```
```
gaussian_transfer_entropy([[0.5, 0], [0.8, 0]], [[1, 0], [0, 1]])  -> [0.4057799, 0.0]
```

### Constraints
- \(1 \le n \le 3000\); symbols are integers; \(1 \le k, l \le 3\).
- Follow-up: the spectral radius of \(A\) is below 0.98; one test has a coupling of \(10^{-3}\), where the answer is
  about \(4 \times 10^{-6}\) bits and a ratio of variances that differ by a few parts in a million.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Do you see TE as a conditional mutual information, and can you write it as a combination of four entropies of
  the same samples?
- Why condition on the target's own past, and what goes wrong with a lagged correlation or a lagged MI when \(y\)
  is autocorrelated or when both series follow a common driver?
- For Gaussian data: can you show that TE is half the log of a ratio of conditional variances, i.e. a Granger
  causality test in disguise?
- Plug-in TE is biased upward like any plug-in MI. How would you decide whether a measured TE is real?
