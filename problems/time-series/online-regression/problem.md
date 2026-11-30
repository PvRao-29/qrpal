---
title: Online Regression
difficulty: Medium
order: 6
minutes: 25
tags: online algorithms, regression, exponential weighting
refs: Max Dama on Automated Trading, §4.8 (Toolbox: fast online algorithms for covariance, variance and linear regression)
---
A live strategy cannot refit a regression on the full history at every tick, and it must not use data from the
future. Build a regression of \(y\) on \(x\) that updates in \(O(1)\) per observation and forgets old data
exponentially.

Both series are treated as having **mean zero** (think short-horizon returns), so the fit has **no intercept**.
The object keeps three exponentially weighted second moments. On each new pair \((x, y)\):

$$\begin{aligned}
\text{var}_x &\leftarrow \text{var}_x + w\,(x^2 - \text{var}_x)\\
\text{cov} &\leftarrow \text{cov} + w\,(x\,y - \text{cov})\\
\text{var}_y &\leftarrow \text{var}_y + w\,(y^2 - \text{var}_y)
\end{aligned}$$

where \(w\) is the constructor's `weight`. The **first** pair initialises them directly: \(\text{var}_x = x^2\),
\(\text{cov} = x\,y\), \(\text{var}_y = y^2\).

```
class OnlineRegression:
    def __init__(self, weight: float)
    def update(self, x: float, y: float) -> None
    def beta(self) -> float
    def corr(self) -> float            # follow-up
    def residual_var(self) -> float    # follow-up
```

**Part 1.** `beta()` returns the slope \(\beta\) that minimises the exponentially weighted mean of
\((y - \beta x)^2\), using the same weights as the moments above. Work out what that is in terms of the three stored
numbers. It returns `None` before any data and whenever \(\text{var}_x = 0\). `update` returns `None`.

### Example
```
r = OnlineRegression(0.5)
r.beta()            -> None
r.update(1, 2)      # var_x = 1,  cov = 2,  var_y = 4
r.beta()            -> 2.0
r.update(3, 2)      # var_x = 1 + 0.5*(9 - 1) = 5,  cov = 2 + 0.5*(6 - 2) = 4,  var_y = 4
r.beta()            -> 0.8
```

### Follow-up: how good is the fit?
- `corr()`: the correlation between \(x\) and \(y\) implied by the three moments (means taken as zero). `None`
  before any data, or if \(\text{var}_x = 0\) or \(\text{var}_y = 0\).
- `residual_var()`: the exponentially weighted mean of the squared residual \((y - \beta x)^2\) at the current
  \(\beta\), i.e. the part of \(\text{var}_y\) that the fit does not explain. `None` whenever `corr()` is `None`.

Continuing the example, after both updates:

```
r.corr()            -> 0.894427191       # 4 / sqrt(5 * 4)
r.residual_var()    -> 0.8
```

### Constraints
- \(0 < \text{weight} \le 1\); inputs satisfy \(|x|, |y| \le 100\); up to \(10^5\) calls per object.
- Every method must be \(O(1)\) time and the object \(O(1)\) memory: do not store the history.
- Numbers are checked to \(10^{-6}\) (relative or absolute). A moment is exactly zero only when every product that
  went into it was zero, so compare with `== 0`.

### What the interviewer is probing
- Do you recognise each moment as an EMA of a product, and the slope as weighted least squares through the origin?
- Can you get the unexplained variance from the stored moments instead of keeping residuals?
- Can you say when assuming a zero mean is harmless, when it is not, and how `weight` maps to a window length?
