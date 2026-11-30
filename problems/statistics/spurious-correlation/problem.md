---
title: Spurious Correlation
difficulty: Medium
order: 11
minutes: 20
tags: correlation, significance, fisher transformation, sample size
refs: Max Dama on Automated Trading, §6.2 (Multiple Strategies: spurious correlation)
---
Two return series that have nothing to do with each other will still show a non-zero sample correlation. How
large does a sample correlation \(r\), computed from \(n\) pairs, have to be before you take it seriously?

Use the **Fisher transformation**: for bivariate normal data with true correlation \(\rho\), the quantity
\(\operatorname{atanh}(r)\) is approximately normal with mean \(\operatorname{atanh}(\rho)\) and standard error
\(1/\sqrt{n - 3}\). Call \(r\) *significant at \(z\)* when \(\operatorname{atanh}(r)\) is at least \(z\)
standard errors away from zero, in either direction.

Return the smallest \(|r|\) that is significant at \(z\) with \(n\) observations.

```
min_significant_corr(n: int, z: float) -> float
```

### Example
```
min_significant_corr(10, 1.96)  -> 0.6296345
min_significant_corr(185, 1.96) -> 0.1442712
```

With ten observations, a correlation of 0.6 between two unrelated series is unremarkable.

### Follow-up: turning it around
**(a)** You measured a correlation \(r\). Return the smallest number of observations \(n\) for which that
\(r\) is significant at \(z\) under the rule above. The rule needs \(n \ge 4\), so never return less than 4.

```
sample_size_for_corr(r: float, z: float) -> int
```

```
sample_size_for_corr(0.1, 1.96)  -> 385
sample_size_for_corr(-0.3, 1.96) -> 44
```

**(b)** The classical alternative is a t-test. Regress one series on the other by ordinary least squares with
an intercept. The t-statistic of the slope (the slope divided by its standard error, with the residual
variance estimated as the residual sum of squares over \(n - 2\)) can be written in terms of \(r\) and \(n\)
alone. Return it. Under zero true correlation and normal data it follows a Student t distribution with
\(n - 2\) degrees of freedom.

```
corr_t_stat(r: float, n: int) -> float
```

```
corr_t_stat(0.6, 18) -> 3.0
```

### Constraints
- `min_significant_corr`: \(4 \le n \le 10^6\), \(z > 0\).
- `sample_size_for_corr`: \(0 < |r| < 1\), \(z > 0\); the sign of \(r\) does not matter. The test inputs keep
  the real-valued bound on \(n\) well away from a whole number, so rounding error never decides the answer.
- `corr_t_stat`: \(|r| < 1\), \(n \ge 3\); the result has the sign of \(r\).
- Floats are checked to a relative tolerance of \(10^{-9}\); the sample size must be the exact integer.

### What the interviewer is probing
- Do you know the scale of correlation noise (roughly \(1/\sqrt n\)) without looking anything up?
- Can you invert a significance rule to get a required sample size, and handle the rounding and the sign?
- What happens to "significant at 5%" when you screen several hundred candidate signals and keep the best?
