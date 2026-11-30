---
title: Jackknife Bias and Variance
difficulty: Easy
order: 3
minutes: 15
tags: jackknife, bias, standard error
---
The **jackknife** estimates the bias and the standard error of a statistic \(\hat\theta = T(x_1, \dots, x_n)\) from
the data alone. Recompute the statistic \(n\) times, each time leaving out one observation:
\(\hat\theta_{(i)} = T(\text{all } x \text{ except } x_i)\), and let \(\bar\theta_{(\cdot)} = \frac1n\sum_i \hat\theta_{(i)}\). Then

$$\widehat{\text{bias}} = (n-1)\big(\bar\theta_{(\cdot)} - \hat\theta\big), \qquad \widehat{\text{se}} = \sqrt{\frac{n-1}{n}\sum_{i=1}^{n}\big(\hat\theta_{(i)} - \bar\theta_{(\cdot)}\big)^2}.$$

Implement it for four statistics, chosen by name:

| `stat` | \(T(x_1, \dots, x_n)\) |
|---|---|
| `"mean"` | \(\bar x\) |
| `"plugin_variance"` | \(\frac1n\sum_i (x_i - \bar x)^2\) (divide by \(n\)) |
| `"mean_squared"` | \(\bar x^{\,2}\) |
| `"median"` | the middle value for odd \(n\), the average of the two middle values for even \(n\) |

Return `[theta_hat, bias, se]`, or `None` if there are fewer than two observations.

```
jackknife(xs: list, stat: str) -> list
```

### Example
```
jackknife([1, 2, 3, 4, 10], "mean")             -> [4.0, 0.0, 1.5811388]     # se = s / sqrt(n)
jackknife([1, 2, 3, 4, 10], "plugin_variance")  -> [10.0, -2.5, 8.3572626]
```

For the variance, the five leave-one-out values are 9.6875, 11.25, 12.1875, 12.5 and 1.25, with mean 9.375, so
the bias estimate is \(4 \times (9.375 - 10) = -2.5\). Note what \(\hat\theta - \widehat{\text{bias}} = 12.5\) is.

### Follow-up: the median
```
jackknife([1, 2, 3, 4, 10], "median")           -> [3.0, 0.0, 0.8944272]
```
Compute it, then look at which values the leave-one-out medians can take when \(n\) is even. (Not graded, but
an interviewer will ask: is this a standard error you would trust?)

### Constraints
- \(1 \le n \le 2000\); values are finite with \(|x| \le 10^7\).
- In every test the mean is within a few standard deviations of zero, except one `"plugin_variance"` test whose
  values all sit near \(10^6\) with spread about 1. There a variance computed as \(\overline{x^2} - \bar x^2\) has
  lost almost every digit: compute it from deviations.
- Answers are checked to a relative tolerance of \(10^{-8}\) (absolute \(10^{-9}\)); a bias that is exactly zero in
  exact arithmetic may come back as rounding noise below that.

### What the interviewer is probing
- Do you know what the jackknife estimates, and the exact results it gives for the mean and the plug-in
  variance?
- Can you explain the factor \(n - 1\) in both formulas (each leave-one-out sample differs from the full one by a
  single point, so the spread of the \(\hat\theta_{(i)}\) is about \(1/(n-1)\) of the sampling spread)?
- Do you know where it fails: non-smooth statistics such as the median or a quantile.
