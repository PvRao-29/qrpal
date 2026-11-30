---
title: The Two Regression Lines
difficulty: Easy
order: 1
minutes: 15
tags: ols, correlation, regression to the mean
refs: Bester, Interview Primer, ch. 3.2 (Simple linear regression); MIT Quant Bible, §4.4 (Brainteasers about Regression); Zhou, ch. 4.5 (Optimal hedge ratio)
---
Fit the straight line \(\hat y = a + b\,x\) to \(n\) points \((x_i, y_i)\) by least squares, i.e. choose \(a\) and
\(b\) to minimise the sum of squared **vertical** misses \(\sum_i (y_i - a - b x_i)^2\). Return the intercept, the
slope and the \(R^2\) of the fit.

```
simple_ols(x: list, y: list) -> list      # [intercept, slope, r_squared]
```

Conventions:
- \(R^2 = 1 - \mathrm{RSS}/\mathrm{TSS}\), with \(\mathrm{RSS} = \sum_i (y_i - \hat y_i)^2\) and
  \(\mathrm{TSS} = \sum_i (y_i - \bar y)^2\).
- If every \(x_i\) is the same, no slope is identified: return `None` (whatever \(y\) is).
- If every \(y_i\) is the same, the fitted line is flat and there is nothing to explain: return
  `r_squared = 0.0` (with slope 0 and intercept \(\bar y\)).

### Example
```
simple_ols([1, 2, 3, 4, 5], [2, 4, 5, 4, 5]) -> [2.2, 0.6, 0.6]
```
Here \(\bar x = 3\), \(\bar y = 4\), \(\sum (x_i - \bar x)(y_i - \bar y) = 6\), \(\sum (x_i - \bar x)^2 = 10\) and
\(\sum (y_i - \bar y)^2 = 6\).

### Follow-up: turn the regression around
You regressed \(y\) on \(x\) and kept only two numbers: the slope and the \(R^2\). A colleague now wants the slope
of the **other** regression, \(x\) on \(y\), on the same data (both series have positive variance). Work out
what it must be from those two numbers alone.

```
reverse_slope(slope_yx: float, r_squared: float) -> float
```

```
reverse_slope(0.6, 0.6) -> 1.0     # the data above; note this is not 1 / 0.6
reverse_slope(0.0, 0.0) -> 0.0     # zero slope means zero covariance, so the reverse slope is zero too
```

Finally, write the slope of \(y\) on \(x\) when all you are told is the correlation and the two standard
deviations (both computed with the same convention, sample or population):

```
slope_from_stats(rho: float, sd_x: float, sd_y: float) -> float
```

```
slope_from_stats(0.5, 2.0, 3.0) -> 0.75
```

### Constraints
- `x` and `y` have the same length \(n\), \(2 \le n \le 200\).
- The degenerate cases (all \(x\) equal, all \(y\) equal) only appear with exactly equal values, so
  `max(v) == min(v)` is a safe test.
- `reverse_slope`: \(0 \le\) `r_squared` \(\le 1\), and `r_squared` is 0 whenever `slope_yx` is 0.
- `slope_from_stats`: \(-1 \le \rho \le 1\), `sd_x` > 0, `sd_y` > 0.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-9}\) near zero).

### What the interviewer is probing
- Can you write slope \(= \mathrm{Cov}(x, y)/\mathrm{Var}(x) = \rho\, s_y / s_x\) and \(R^2 = \rho^2\) without
  looking anything up?
- Do you know that regressing \(x\) on \(y\) is not the same line read sideways, and that the two slopes multiply
  to \(R^2\) rather than to 1?
- Can you explain regression to the mean from the fact that the slope in standard units is \(\rho\), not 1?
