---
title: The Epps Effect
difficulty: Hard
order: 21
minutes: 45
tags: asynchronous data, epps effect, linearity of expectation
---
Measure the correlation of two stocks from 1-second returns and you get a much smaller number than from 5-minute
returns. This is the **Epps effect**, and much of it is purely mechanical: when you sample on a fine grid, one stock
has often not traded yet, so its "return" is zero while the other's is not. Compute the effect exactly in a simple
model.

**Model.** Time runs in integer steps. Two latent log prices move every step by a pair of shocks with unit variances
and correlation \(\rho\), independent across steps. At each step, stock \(a\) prints a trade with probability \(p_a\)
and stock \(b\) with probability \(p_b\), independently of each other, of the prices and of the past. The observed
price is the latent price at the stock's last print, and the process has been running forever.

You sample both observed prices every \(k\) steps (previous tick) and compute returns over each interval
\((t, t+k]\). Let \(r_a, r_b\) be the two returns over one such interval.

```
expected_overlap(pa: float, pb: float, k: int) -> float          # E[r_a r_b] / rho
epps_correlation(rho: float, pa: float, pb: float, k: int) -> float
```

`epps_correlation` is \(E[r_ar_b]/\sqrt{E[r_a^2]\,E[r_b^2]}\): the ratio of the expected realised covariance to the
expected realised variances (not the expected sample correlation). Work out \(E[r_a^2]\) too.

### Example
```
expected_overlap(1.0, 1.0, 7)              -> 7.0          # everything trades: no effect
expected_overlap(0.5, 0.5, 1)              -> 0.3333333333333333
epps_correlation(0.6, 0.2, 0.05, 1)        -> 0.025
epps_correlation(0.6, 0.2, 0.05, 100)      -> 0.50056245027695
```

A true correlation of 0.6 shows up as 0.025 on the finest grid and 0.50 at a hundred steps.

### Follow-up: how coarse must you sample?
Return the smallest \(k \ge 1\) at which `epps_correlation` reaches the fraction `frac` of \(\rho\), that is,
\(E[\text{overlap}]/k \ge\) `frac`.

```
sampling_for(pa: float, pb: float, frac: float) -> int

sampling_for(0.5, 0.5, 0.9)     -> 14
```

### Constraints
- \(0.01 \le p_a, p_b \le 1\), \(1 \le k \le 5000\), \(0 < \) `frac` \(< 1\); the answer to `sampling_for` is below \(10^6\).
- Checked to a relative tolerance of \(10^{-9}\); `sampling_for` exactly (no test has the ratio within \(10^{-9}\) of
  `frac` at the answer).

### What the interviewer is probing
- Can you write the previous-tick return as the latent move between two last-print times, and the covariance as
  \(\rho\) times the expected number of latent steps the two moves share?
- Can you compute that expectation with linearity (step by step, using independence of the two print processes)?
- Do you see why the variance is unbiased while the covariance is not, how the effect fades as \(1 - D/k\), and
  what that says about Hayashi-Yoshida?
