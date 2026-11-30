---
title: Which Way to Regress
difficulty: Easy
order: 2
minutes: 10
tags: hedge ratio, total least squares, ols
---
To hedge stock \(y\) with stock \(x\) you need a ratio: how many units of \(x\) per unit of \(y\). Regress \(y\) on \(x\)
and you get one number. Regress \(x\) on \(y\) and invert, and you get a different one, because each regression
blames all the noise on the variable on the left. **Total least squares** (orthogonal regression) treats the two
legs alike: it fits the line that minimises the sum of squared **perpendicular** distances from the points.

All three lines pass through the means \((\bar x, \bar y)\). With centred sums \(S_{xx} = \sum (x_i - \bar x)^2\),
\(S_{yy}\) and \(S_{xy} = \sum (x_i - \bar x)(y_i - \bar y)\), return the slope (units of \(y\) per unit of \(x\)) of:

```
ols_hedge(y: list, x: list) -> float        # OLS of y on x, with an intercept
reverse_hedge(y: list, x: list) -> float    # 1 / (slope of the OLS regression of x on y)
tls_hedge(y: list, x: list) -> float        # the total least squares line
```

- `None` if there are fewer than 2 points, and whenever the slope is undefined: `ols_hedge` when \(S_{xx} = 0\),
  `reverse_hedge` when \(S_{xy} = 0\).
- `tls_hedge`: if every direction through the means fits equally well (\(S_{xy} = 0\) and \(S_{xx} = S_{yy}\)),
  return `None`; if the best line is vertical, return `None`; if it is horizontal, return `0.0`.

### Example
```
x = [1, 2, 3, 4, 5]
y = [7, 11, 12, 11, 9]        # Sxx = 10, Syy = 16, Sxy = 4
ols_hedge(y, x)      -> 0.4
reverse_hedge(y, x)  -> 4.0
tls_hedge(y, x)      -> 2.0
tls_hedge(x, y)      -> 0.5
```

### Follow-up: standardise first
Total least squares depends on units: quote \(y\) in cents and its slope does not simply scale by 100. One fix is to
standardise both series (divide each by its standard deviation), fit total least squares there, and map the slope
back to units of \(y\) per unit of \(x\).

```
rma_hedge(y: list, x: list) -> float
```

`None` when the fit on standardised data has no unique direction or a series is constant.

```
rma_hedge(y, x)      -> 1.2649110640673518      # sqrt(1.6)
```

### Constraints
- \(1 \le n \le 1000\); `x` and `y` have the same length. Values up to \(10^5\) in size, at most 6 decimal places.
- Checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)). Exactly uncorrelated and constant inputs are
  small integers, so their \(S_{xy}\) or \(S_{xx}\) is exactly zero.
- One hidden test has two nearly uncorrelated series on very different scales: the obvious closed form loses most
  of its digits there.

### What the interviewer is probing
- Do you know that regressing \(y\) on \(x\) and \(x\) on \(y\) give different hedge ratios, and which way each is
  biased when both prices are noisy?
- Can you set up the perpendicular-distance objective and recognise its solution as the leading eigenvector of
  the 2 by 2 covariance matrix?
- Do you see that symmetry costs you unit invariance, and what standardising does?
