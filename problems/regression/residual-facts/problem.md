---
title: What the Residuals Must Satisfy
difficulty: Easy
order: 3
minutes: 10
tags: residuals, normal equations, intercept
refs: MIT Quant Bible, §4.5 (The Econometrics Perspective: residuals have zero mean and are uncorrelated with the inputs); Bester, Interview Primer, ch. 3.1.5 (Least squares); Max Dama on Automated Trading, §4.8 (Toolbox: linear regression with no intercept)
---
Fit the least-squares line \(\hat y = a + b\,x\) (with an intercept) to \(n\) points and return what is left
over: the residuals \(e_i = y_i - a - b\,x_i\), in the order of the data.

```
residuals(x: list, y: list) -> list
```

Return `None` if every \(x_i\) is the same (no slope is identified).

Before you code it, decide what \(\sum_i e_i\) and \(\sum_i x_i e_i\) have to be, for any data whatsoever. Then
check your output against that.

### Example
```
residuals([1, 2, 3, 4, 5], [2, 4, 5, 4, 5]) -> [-0.8, 0.6, 1.0, -0.6, -0.2]
```
The fitted line is \(\hat y = 2.2 + 0.6\,x\).

### Follow-up: drop the intercept
Short-horizon return models are often fitted **through the origin**: \(\hat y = b\,x\), with no constant. Return
the slope that minimises \(\sum_i (y_i - b\,x_i)^2\):

```
slope_through_origin(x: list, y: list) -> float
```

and then, for that no-intercept fit with residuals \(e_i = y_i - b\,x_i\), the two sums from above:

```
residual_checks(x: list, y: list) -> list      # [sum of e_i, sum of x_i * e_i]
```

Both functions return `None` if every \(x_i\) is zero.

```
slope_through_origin([1, 2, 3, 4, 5], [2, 4, 5, 4, 5]) -> 1.2
residual_checks([1, 2, 3, 4, 5], [2, 4, 5, 4, 5])      -> [2.0, 0.0]
```

One of the two sums is no longer what it was with an intercept. Be ready to say which, why, and what that does
to \(R^2\).

### Constraints
- `x` and `y` have the same length \(n\), \(2 \le n \le 200\), values between \(-100\) and 100.
- The degenerate cases only appear with exactly equal values (`max(x) == min(x)`, or every `x` equal to 0).
- Every number is checked to a relative tolerance of \(10^{-9}\) or an absolute tolerance of \(10^{-9}\),
  whichever is looser, so a sum that should be zero may come out as \(10^{-14}\).

### What the interviewer is probing
- Do you know that the first-order conditions of least squares **are** statements about the residuals: one
  orthogonality condition per fitted coefficient?
- Can you say what you lose when you drop the intercept (residuals that average to zero, a line through the
  point of means, an \(R^2\) that means what you think it means)?
- Do you know the no-intercept slope is \(\sum x_i y_i / \sum x_i^2\), not covariance over variance?
