---
title: Delta Method for a Ratio
difficulty: Easy
order: 1
minutes: 10
tags: delta method, standard error, bias
---
A desk reports **P&L per share traded**: over \(n\) days it adds up the P&L \(x_i\) and the shares traded \(y_i\) and
divides, \(\hat R = \sum x_i / \sum y_i = \bar x / \bar y\). The days are independent draws of the pair \((X, Y)\) with
\(E[X] = \mu_x\), \(E[Y] = \mu_y \ne 0\), \(\mathrm{Var}(X) = v_x\), \(\mathrm{Var}(Y) = v_y\) and
\(\mathrm{Cov}(X, Y) = c_{xy}\). \(\hat R\) is a smooth function of two sample means, so for large \(n\) it is
approximately normal around \(R = \mu_x / \mu_y\).

Return its **first-order (delta-method) standard error**: the square root of the variance of the linear
approximation of \(\hat R\) around \((\mu_x, \mu_y)\). Return `None` when \(\mu_y = 0\).

```
ratio_se(mx: float, my: float, vx: float, vy: float, cxy: float, n: int) -> float
```

Then estimate the same quantity from data, by plugging the sample moments into your formula. Use the
**plug-in** moments (divide by \(n\)): \(\bar x\), \(\bar y\), \(\frac1n\sum(x_i - \bar x)^2\),
\(\frac1n\sum(y_i - \bar y)^2\) and \(\frac1n\sum(x_i - \bar x)(y_i - \bar y)\). Return `None` if there are fewer than
two days or \(\bar y = 0\).

```
ratio_se_from_data(xs: list, ys: list) -> float
```

### Example
```
ratio_se(1.0, 2.0, 1.0, 1.0, 0.2, 100)           -> 0.0512348    # R = 0.5
ratio_se(2.0, 1.0, 4.0, 1.0, 2.0, 50)            -> 0.0          # X = 2Y exactly: no error at all
ratio_se_from_data([1, 2, 3, 4], [2, 3, 5, 6])   -> 0.0247053    # R-hat = 0.625
```

### Follow-up: the bias
\(\hat R\) is not unbiased: a ratio is a curved function of \(\bar y\). Expand \(\hat R\) to **second** order around
\((\mu_x, \mu_y)\) and return the resulting approximation to \(E[\hat R] - R\), which is of order \(1/n\). Return
`None` when \(\mu_y = 0\).

```
ratio_bias(mx: float, my: float, vx: float, vy: float, cxy: float, n: int) -> float
```

```
ratio_bias(1.0, 2.0, 1.0, 1.0, 0.2, 100)  -> 0.00075
```

### Constraints
- \(1 \le n \le 10^9\); \(v_x, v_y \ge 0\) and \(c_{xy}^2 \le v_x v_y\); up to 5000 days in the data tests.
- Some data tests have a large common level (shares traded around \(10^6\) every day with small variation).
  Moments computed as \(\overline{xy} - \bar x\,\bar y\) lose most of their digits there; centre first.
- When the linearised variance is zero (one variable an exact multiple of the other) return 0.0. If rounding
  leaves a tiny negative number under the square root, treat it as 0.
- Answers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you linearise a function of means and turn the gradient into a variance, including the covariance term?
- Do you see that a positive correlation between numerator and denominator *reduces* the error of a ratio?
- Can you say when the approximation fails (\(\mu_y\) near zero relative to its standard error, so \(\bar y\) can
  change sign) and what the second-order term says about bias?
