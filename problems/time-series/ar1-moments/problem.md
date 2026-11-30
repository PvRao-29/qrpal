---
title: AR(1) Moments
difficulty: Easy
order: 2
minutes: 10
tags: ar(1), stationarity, forecasting
refs: Bester, Interview Primer, question 18 (mean and variance of an AR(1)) and appendix C (crib sheet); Max Dama on Automated Trading, §4.8 (Toolbox)
---
A series follows a first-order autoregression

$$Y_t = c + \phi\,Y_{t-1} + \varepsilon_t,$$

where the shocks \(\varepsilon_t\) are independent of each other and of the past, with mean 0 and standard
deviation \(\sigma > 0\). They need not be normal.

When \(|\phi| < 1\) the process has a **stationary** regime: its mean, its variance and the correlation between two
values a fixed distance apart are the same at every date. Derive the three and return them.

```
ar1_mean(c: float, phi: float) -> float            # E[Y_t]
ar1_variance(phi: float, sigma: float) -> float    # Var(Y_t)
ar1_autocorr(phi: float, h: int) -> float          # Corr(Y_t, Y_{t+h}) for a lag h >= 0
```

Each of the three returns `None` when \(|\phi| \ge 1\), because no stationary regime exists.

### Example
```
ar1_mean(1.0, 0.5)       -> 2.0
ar1_variance(0.6, 2.0)   -> 6.25
ar1_autocorr(0.5, 3)     -> 0.125
ar1_autocorr(-0.8, 3)    -> -0.512
ar1_mean(0.3, 1.0)       -> None      # a random walk with drift has no long-run mean
```

### Follow-up: how fast does it come back, and where will it be?
```
half_life(phi: float) -> float
forecast(c: float, phi: float, y_now: float, h: int) -> float
```

- `half_life`: today the series sits some distance away from its long-run mean. Return the lag \(h\), as a real
  number (do not round), at which the **expected** distance is half of today's. Return `None` unless
  \(0 < \phi < 1\): for \(\phi \le 0\) the deviation vanishes at once or flips sign every step, and for
  \(\phi \ge 1\) it never shrinks.
- `forecast`: the conditional expectation \(E[Y_{t+h} \mid Y_t = y_{\text{now}}]\) for an integer horizon
  \(h \ge 0\). This is defined for **every** \(\phi\), stationary or not, including \(\phi = 1\) exactly, so it
  never returns `None`.

```
half_life(0.5)                 -> 1.0
half_life(0.25)                -> 0.5
forecast(0.0, 0.5, 8.0, 3)     -> 1.0
forecast(2.0, 0.5, 4.0, 10)    -> 4.0     # already at the long-run mean
forecast(0.5, 1.0, 10.0, 4)    -> 12.0    # random walk with drift
```

### Constraints
- \(-2 \le \phi \le 2\), \(|c| \le 10\), \(|y_{\text{now}}| \le 10\), \(0 < \sigma \le 10\), \(0 \le h \le 50\) (an integer).
- Answers are checked to a relative tolerance of \(10^{-9}\): return the closed form, not a simulation.

### What the interviewer is probing
- Do you use stationarity (same mean and variance on both sides of the recursion) to get each answer in one line,
  and can you say where \(|\phi| < 1\) is needed?
- Do you square \(\phi\) in the variance, and keep the sign of \(\phi^h\) in the autocorrelation?
- Can you turn \(\phi\) into something a trader understands (a half-life) and handle the unit-root limit of the
  forecast without dividing by zero?
