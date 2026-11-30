---
title: Half-Life in Calendar Time
difficulty: Easy
order: 4
minutes: 10
tags: ornstein-uhlenbeck, half-life, ar(1)
---
Continuous-time models of a spread use the **Ornstein-Uhlenbeck** (OU) process

$$dX_t = \kappa(\mu - X_t)\,dt + \sigma\,dW_t ,$$

which pulls \(X\) toward its mean \(\mu\) at speed \(\kappa\): the expected gap \(E[X_t] - \mu\) decays like \(e^{-\kappa t}\).
You only ever see it sampled, every \(\Delta t\) (a day is \(\Delta t = 1/252\) if time is in years). Sampled evenly,
an OU process is exactly an AR(1), so a regression of each value on the previous one recovers it.

```
ou_from_ar1(xs: list, dt: float) -> list      # [kappa, mu, half_life]
```

Fit \(x_t = c + \phi\,x_{t-1}\) by OLS **exactly as in "Fitting an AR(1)"** (the \(n-1\) consecutive pairs, with an
intercept), then return the OU speed \(\kappa\) (per unit of time), the long-run mean \(\mu\), and the half-life: the
time, in the same units as `dt`, for the expected gap to the mean to halve. `None` if \(n < 3\), if
\(x_0, \dots, x_{n-2}\) are all equal, or if \(\hat\phi\) is not strictly between 0 and 1.

### Example
```
ou_from_ar1([1, 2, 2, 3], 1)               -> [0.6931471805599453, 3.0, 1.0]     # phi = 0.5, c = 1.5
ou_from_ar1([18, 14, 12, 11, 10.5], 0.5)   -> [1.3862943611198906, 10.0, 0.5]   # halves toward 10 every step
```

### Follow-up: the shortcut
A popular shortcut regresses the **change** \(x_t - x_{t-1}\) on \(x_{t-1}\) (with an intercept, same pairs), calls the
slope \(\hat\lambda\), treats \(-\hat\lambda/\Delta t\) as \(\kappa\), and reports \(\ln 2/\kappa\) as the half-life.

```
approx_half_life(xs: list, dt: float) -> float
```

Return that number, in the units of `dt`; `None` if the regression is undefined or \(\hat\lambda \ge 0\). Find out how
it relates to the exact half-life.

```
approx_half_life([1, 2, 2, 3], 1)   -> 1.3862943611198906
```

### Constraints
- \(0 \le n \le 5000\), \(|x_t| \le 1000\) with at most 4 decimal places, \(0 < \Delta t \le 1\).
- Checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)). Some hidden series have \(\hat\phi\) above 0.99.

### What the interviewer is probing
- Do you know the exact map between an OU process and its sampled AR(1), \(\phi = e^{-\kappa\Delta t}\), and do you keep
  time units straight?
- Do you see that the change regression is the same regression, and that reading its slope as \(\kappa\Delta t\) is an
  Euler approximation that overstates the half-life?
- Do you know what an oscillating series (\(\hat\phi < 0\)) means for the OU model?
