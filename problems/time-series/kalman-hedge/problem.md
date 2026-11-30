---
title: A Dynamic Hedge Ratio
difficulty: Hard
order: 12
minutes: 40
tags: kalman filter, pairs trading, regression, online algorithms
refs: Max Dama on Automated Trading, §4.8 (Toolbox: fast online algorithms, linear regression with no intercept); Bester, Interview Primer, section 3.2 (Simple linear regression); Zhou, ch. 4.5 (Expected Value, Variance & Covariance: Optimal hedge ratio)
---
A rolling-window hedge ratio jumps whenever an old point leaves the window, and its window length is a guess.
The cleaner model says what you actually believe: the hedge ratio drifts slowly, and you learn about it a little
from every new pair of prices. This is "Tracking a Hidden Level" with one change: the hidden state is now a
**coefficient**, seen through a known, time-varying regressor.

$$\beta_t = \beta_{t-1} + w_t, \qquad y_t = \beta_t\,x_t + v_t ,$$

where \(w_t\) has variance \(q\) (how fast the hedge ratio drifts) and \(v_t\) has variance \(r\) (the noise around
the hedge). All \(w\) and \(v\) are independent, normal, mean zero. The \(x_t\) are known numbers (the partner's
price, or a factor return), and everything below is conditional on them. Before any data your belief about
\(\beta_0\) is normal with mean `beta0` and variance `p0`. The pairs \((x_1, y_1), \dots, (x_n, y_n)\) arrive one
at a time (list index 0 holds \(t = 1\)), and \(\beta\) takes a step **before each** observation, including the
first.

```
kalman_beta(y: list, x: list, q: float, r: float, beta0: float, p0: float) -> list
    # [[b_1, ..., b_n], [P_1, ..., P_n]]
```

Return two lists: the filtered means \(b_t = E[\beta_t \mid y_1..y_t]\) and variances
\(P_t = \mathrm{Var}(\beta_t \mid y_1..y_t)\). It must run in \(O(n)\): work out how \((b_t, P_t)\) follows from
\((b_{t-1}, P_{t-1})\) and \((x_t, y_t)\). Empty input gives `[[], []]`.

### Example
```
kalman_beta([3, 0], [1, 1], 1, 1, 0, 1)     -> [[2.0, 0.75], [0.6666666666666666, 0.625]]   # x = 1: the level filter
kalman_beta([2, 3], [1, 2], 0, 1, 0, 1)     -> [[1.0, 1.3333333333333333], [0.5, 0.16666666666666666]]
kalman_beta([5], [0], 0.5, 1, 2, 1)         -> [[2.0], [1.5]]                                # x = 0 says nothing about beta
```

In the second call \(q = 0\), so \(\beta\) never moves and the answer is a Bayesian regression through the origin:
after both points the precision is \(1/1 + (1^2 + 2^2)/1 = 6\) and the mean is \((0 + 1\cdot 2 + 2\cdot 3)/6 = 4/3\).

### Follow-up: checking the model
Each new \(y_t\) arrives with a forecast made just before it, from \(y_1..y_{t-1}\). Return the **standardised
innovations**

$$e_t = \frac{y_t - E[y_t \mid y_1..y_{t-1}]}{\sqrt{\mathrm{Var}(y_t \mid y_1..y_{t-1})}}, \qquad t = 1, \dots, n,$$

```
innovations(y: list, x: list, q: float, r: float, beta0: float, p0: float) -> list    # [e_1, ..., e_n]
```
```
innovations([2, 3], [1, 2], 0, 1, 0, 1)   -> [1.4142135623730951, 0.5773502691896258]   # 2/sqrt(2), 1/sqrt(3)
innovations([5], [0], 0.5, 1, 2, 1)       -> [5.0]
```

When the model and its parameters are right, the \(e_t\) are independent standard normals, so their mean, variance
and autocorrelations are what you use to tune \(q\) and \(r\).

### Constraints
- \(q \ge 0\), \(r > 0\), \(p_0 \ge 0\), \(0 \le n \le 5000\), \(|x_t| \le 1000\), \(|y_t| \le 10^4\); `x` and `y` have
  the same length.
- Checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\) near zero).
- Standard library only. An \(O(n^3)\) batch computation is too slow for the largest hidden test.

### What the interviewer is probing
- Can you redo the predict and update steps when the state enters the observation multiplied by \(x_t\): what are
  the forecast, its variance and the gain, and what happens when \(x_t = 0\)?
- Do you see that \(q = 0\) turns the filter into recursive least squares, and \(x_t = 1\) into the level filter?
- Do you form the innovation from the **prediction** (before the update), and can you say what its statistics
  tell you about \(q\) and \(r\)?
