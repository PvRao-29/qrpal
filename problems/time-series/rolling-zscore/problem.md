---
title: Rolling Z-Score
difficulty: Medium
order: 4
minutes: 20
tags: rolling window, normalisation, running sums
refs: Max Dama on Automated Trading, §4.8 (Toolbox: normalization); Palomar, Backtesting Portfolios (look-ahead bias)
---
A raw signal means little until you know what is normal for it. The usual fix is to z-score each value against
its own recent history: how many standard deviations is today's value from the trailing average?

For a series \(x_0, \dots, x_{n-1}\) and a window length \(w\), the window for index \(t\) is the \(w\) values
**ending at \(t\), inclusive**: \(x_{t-w+1}, \dots, x_t\). With \(m_t\) the mean of those values and \(s_t\) their
**sample** standard deviation (divisor \(w - 1\)),

$$z_t = \frac{x_t - m_t}{s_t}.$$

```
rolling_zscore(xs: list, window: int) -> list
```

Return a list of length \(n\):

- indices \(t < w - 1\) have no full window: `None`;
- if all \(w\) values in a window are equal, \(s_t = 0\) and the z-score is undefined: `None` at that index;
- otherwise the float \(z_t\).

The window never looks past \(t\). The series can be long and the window a sizeable fraction of it, so the whole
call must run in **\(O(n)\)** time, independent of \(w\).

### Example
```
rolling_zscore([1, 2, 3, 4, 5], 3)        -> [None, None, 1.0, 1.0, 1.0]
rolling_zscore([1, 3, 3, 2], 2)           -> [None, 0.7071067811865475, None, -0.7071067811865475]
rolling_zscore([4, 7, 7, 7, 7, 9], 3)     -> [None, None, 0.5773502691896258, None, None, 1.1547005383792517]
```

In the first, every window is three consecutive integers: mean one below the last value, sample standard deviation
1. In the last, the windows ending at indices 3 and 4 are `[7, 7, 7]`.

### Constraints
- \(0 \le n \le 10^5\), \(2 \le w \le 10^5\) (if \(w > n\) every entry is `None`), \(|x_t| \le 1000\).
- Numbers are checked to \(10^{-6}\) (relative or absolute), which leaves room for the rounding of running sums.
- **Flat windows.** Any test series that contains a window of equal values consists of integers only, so sums of
  \(x\) and \(x^2\) are exact and such a window has a computed variance of exactly 0. If you update a mean and a
  variance incrementally with floats instead, detect a flat window directly (the current run of equal values is at
  least \(w\) long) rather than waiting for a float to hit 0.
- The Complexity button benchmarks \(w = n/4\): recomputing every window from scratch is \(O(n\,w)\) and shows up
  as quadratic there. The last hidden test is too large for it.

### What the interviewer is probing
- Can you slide the window in \(O(1)\) per step (running sums of \(x\) and \(x^2\), or a mean-and-variance
  update) instead of recomputing?
- Are you careful about conventions: window ends at \(t\), sample versus population standard deviation, what to do
  before the first full window and when the variance is zero?
- Do you know when running sums lose precision, and do you understand why including even one future point in the
  window would invalidate a backtest?
