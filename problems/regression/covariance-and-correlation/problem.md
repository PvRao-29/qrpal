---
title: Covariance and Correlation
difficulty: Easy
order: 1
minutes: 10
tags: covariance, correlation, units
refs: Bester, Interview Primer, ch. 3.2 (Simple linear regression); MIT Quant Bible, §4.5 (The Econometrics Perspective: regression coefficients as covariances); Zhou, ch. 4.5 (Expected Value, Variance & Covariance)
---
Every regression coefficient is built from two ingredients: how much two series move together (covariance) and
how much each one moves on its own (variance). Compute them from data.

```
covariance(x: list, y: list) -> float
correlation(x: list, y: list) -> float
```

Conventions:
- **Sample covariance**, dividing by \(n - 1\):
  $$\mathrm{cov}(x, y) = \frac{1}{n-1}\sum_{i=1}^{n} (x_i - \bar x)(y_i - \bar y).$$
  Return `None` if \(n < 2\).
- **Correlation** is the covariance divided by the two sample standard deviations (also with \(n - 1\)):
  \(r = \mathrm{cov}(x, y) / (s_x s_y)\). Return `None` if \(n < 2\) or if either series is constant (a standard
  deviation of zero).

### Example
```
x = [1, 2, 3, 4, 5]      y = [2, 4, 5, 4, 5]

covariance(x, y)  -> 1.5          # sum of products of deviations is 6, divided by 4
correlation(x, y) -> 0.774597     # 6 / sqrt(10 * 6)
correlation([1, 2, 3], [7, 7, 7]) -> None
```

### Follow-up: change the units
A colleague reports the correlation \(\rho\) and the covariance of two variables \(X\) and \(Y\). You need the
same two numbers for rescaled and shifted versions, \(aX + b\) and \(cY + d\) (returns in percent instead of
decimals, a short position instead of a long one, prices quoted from a different base). Work out what the
transformation does. The shifts \(b\) and \(d\) are not even passed in: decide for yourself why.

```
corr_after_affine(rho: float, a: float, c: float) -> float     # Corr(aX + b, cY + d)
cov_after_affine(cov: float, a: float, c: float) -> float      # Cov(aX + b, cY + d)
```

`corr_after_affine` returns `None` if \(a = 0\) or \(c = 0\), because a constant has no correlation with
anything. `cov_after_affine` is defined for every \(a\) and \(c\).

```
corr_after_affine(0.3, 100.0, 252.0) -> 0.3
corr_after_affine(0.3, -1.0, 2.0)    -> -0.3
cov_after_affine(1.5, 100.0, 100.0)  -> 15000.0
```

### Constraints
- `x` and `y` have the same length \(n\), \(0 \le n \le 200\).
- A constant series only appears with exactly equal values, so `max(v) == min(v)` is a safe test.
- \(-1 \le \rho \le 1\); \(a\), \(c\) and `cov` are any real numbers.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\) near zero).

### What the interviewer is probing
- Do you know the definitions cold, including which of the two numbers depends on the \(n - 1\) convention and
  which does not?
- Can you say what happens to each under a change of units, and that a sign flip is the only thing that touches
  correlation?
- Do you keep straight that covariance has units (so its size means nothing on its own) while correlation does
  not?
