---
title: Confidence Interval for a Mean
difficulty: Easy
order: 1
minutes: 15
tags: confidence interval, standard error, t-statistic
refs: MIT Quant Bible, §3.2 (Confidence Intervals) and §4.5 (The Econometrics Perspective)
---
You have \(n\) independent observations of the same quantity and want a range for its true mean. Use the
normal approximation: centre the interval on the sample mean and go \(z\) standard errors of the mean to each
side. Estimate the spread of the data with the **sample** standard deviation (the one that divides by
\(n - 1\)).

```
mean_ci(xs: list, z: float) -> list      # [lo, hi]
```

Return `None` if there are fewer than two observations.

### Example
Five commutes took 20, 40, 35, 15 and 25 minutes. The sample mean is 27 and the sample variance is 107.5.

```
mean_ci([20, 40, 35, 15, 25], 1.96)  -> [17.9119, 36.0881]
mean_ci([20, 40, 35, 15, 25], 1.645) -> [19.3724, 34.6276]
```

That interval is a statement about the *average* commute. "How long should I allow so that I am on time 95% of
days?" is a different question, about a *single* commute, and its answer does not shrink as you collect more
data: mean plus 1.645 sample standard deviations, about 44.1 minutes here, if commutes are roughly normal. (Not
graded, but be ready to say which of the two you are computing.)

### Follow-up: how much data, and comparing two samples
**(a)** A coin lands heads with probability \(p \ne 0.5\). You will flip it \(n\) times and compare the
fraction of heads with 0.5. If the coin were fair, that fraction would have standard error \(0.5/\sqrt n\).
Return the smallest \(n\) for which the coin's expected fraction of heads, \(p\), is at least \(z\) of those
fair-coin standard errors away from 0.5.

```
flips_needed(p: float, z: float) -> int
```

```
flips_needed(0.51, 2)   -> 10000
flips_needed(0.6, 1.96) -> 97
```

**(b)** Two independent samples `a` and `b`, possibly of different sizes and with different spreads. Return the
t-statistic for the difference of their means: \(\bar a - \bar b\) divided by its estimated standard error,
where each sample's variance is estimated **separately** from that sample alone with the \(n - 1\) divisor
(the unpooled, or Welch, form; do not pool the two variances).

```
two_sample_t(a: list, b: list) -> float
```

```
two_sample_t([1, 3], [2, 4, 6]) -> -1.3093
```

Return `None` if either sample has fewer than two values, or if both sample variances are zero.

### Constraints
- Up to 200 values per list, \(z > 0\), \(0 < p < 1\) with \(|p - 0.5| \ge 0.001\).
- Floats are checked to a relative tolerance of \(10^{-9}\); `flips_needed` must be the exact integer.
- Apart from a 51% or 49% coin at \(z = 2\), where the bound is exactly 10000, the inputs to `flips_needed`
  keep the real-valued bound on \(n\) at least 0.01 away from a whole number, so floating-point rounding
  never decides the answer.

### What the interviewer is probing
- Do you separate the standard deviation of the data from the standard error of the mean, and know which one
  shrinks with \(\sqrt n\)?
- Do you see that resolving an edge of size \(\epsilon\) costs on the order of \(1/\epsilon^2\) observations?
- Can you say when a normal critical value is too optimistic (small \(n\)) and what replaces it?
- Do you know what pooling the variances assumes, and why the unpooled form is the safer default?
