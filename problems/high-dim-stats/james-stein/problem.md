---
title: Shrinking Many Means at Once
difficulty: Easy
order: 2
minutes: 10
tags: james-stein, shrinkage, mean squared error
refs: James and Stein, "Estimation with quadratic loss", Proc. Fourth Berkeley Symposium (1961); Efron and Morris, "Stein's paradox in statistics", Scientific American 236 (1977); MIT Quant Bible, §4.3 (ridge and lasso as shrinkage methods)
---
You have \(p\) unrelated quantities to estimate: the true Sharpe ratios of \(p\) strategies, say. For each you
see one noisy measurement, and the noise is normal with a **known** variance \(\sigma^2\):

$$x \sim N(\theta, \sigma^2 I_p).$$

The loss is the total squared error \(\lVert \hat\theta - \theta \rVert^2\). The obvious estimate
\(\hat\theta = x\) has risk \(p\sigma^2\), and when \(p \ge 3\) it can be beaten for **every** \(\theta\) by
pulling the whole vector towards zero by a data-dependent factor:

$$\hat\theta_{JS} = \Big(1 - \frac{(p - 2)\,\sigma^2}{\lVert x \rVert^2}\Big)\, x .$$

Implement it and its **positive-part** version, which clips the factor at zero (when \(\lVert x\rVert^2\) is
below \((p-2)\sigma^2\) the plain factor is negative and flips the sign of every estimate, which is never a good
idea):

$$\hat\theta_{JS+} = \max\Big(0,\ 1 - \frac{(p - 2)\,\sigma^2}{\lVert x \rVert^2}\Big)\, x .$$

```
james_stein(x: list, sigma2: float) -> list
james_stein_plus(x: list, sigma2: float) -> list
```

Conventions: if every \(x_i\) is 0, `james_stein` returns `None` (the factor is undefined) and
`james_stein_plus` returns a list of zeros. With \(\sigma^2 = 0\) there is no noise and both return \(x\).

Then convince yourself where \(p - 2\) comes from: it is not a tuning constant.

### Example
```
james_stein([1, 2, 2], 1.0)            -> [0.888889, 1.777778, 1.777778]    # ||x||^2 = 9, factor 1 - 1/9
james_stein([3, 0, 4, 0, 0], 1.0)      -> [2.64, 0.0, 3.52, 0.0, 0.0]       # factor 1 - 3/25
james_stein([0.1, -0.2, 0.2], 1.0)     -> [-1.011111, 2.022222, -2.022222]  # factor 1 - 1/0.09 < 0
james_stein_plus([0.1, -0.2, 0.2], 1.0) -> [0.0, 0.0, 0.0]
```

### Follow-up: shrink towards the average instead
Pulling towards zero helps most when the true means are near zero. If they cluster around some unknown common
level, shrink each deviation from the sample average \(\bar x\) instead, with the positive part:

$$\hat\theta_i = \bar x + \max\Big(0,\ 1 - \frac{(p - 3)\,\sigma^2}{\sum_j (x_j - \bar x)^2}\Big)(x_i - \bar x).$$

```
james_stein_to_mean(x: list, sigma2: float) -> list
```

If every \(x_i\) is equal, return \(x\) itself (every deviation is zero). Why \(p - 3\) here?

```
james_stein_to_mean([0, 0, 2, 2], 1.0)   -> [0.25, 0.25, 1.75, 1.75]       # factor 1 - 1/4
```

### Constraints
- `james_stein` and `james_stein_plus`: \(3 \le p \le 60\); `james_stein_to_mean`: \(4 \le p \le 60\).
  \(\sigma^2 \ge 0\). Entries of \(x\) can be as large as \(10^9\) in absolute value.
- A factor exactly at the boundary (\(\lVert x\rVert^2 = (p-2)\sigma^2\)) is 0, and is tested.
- Every entry is checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\) near zero).

### What the interviewer is probing
- Do you know Stein's result, that the sample mean is inadmissible in three or more dimensions, and can you say
  why that is not a paradox (the loss adds up errors on unrelated problems)?
- Can you derive the constant, either from Stein's unbiased risk estimate or as an empirical-Bayes estimate
  of the posterior shrinkage factor?
- Do you see that the amount of shrinkage is estimated from the spread of the data, and is small when the
  means are far from the target?
