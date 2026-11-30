---
title: Pairs Spread
difficulty: Medium
order: 10
minutes: 25
tags: pairs trading, mean reversion, regression, look-ahead
refs: Zhou, ch. 4.5 (Expected Value, Variance & Covariance: Optimal hedge ratio); Bester, Interview Primer, section 3.2 (Simple linear regression); Palomar, Backtesting Portfolios (walk-forward backtesting: each decision uses only data that predates it); Max Dama on Automated Trading, §4.8 (Toolbox: regression on a lagging window)
---
Two stocks in the same business tend to move together. Neither price is stationary, but if the right
combination of them is, you can trade the gap: sell the one that is rich, buy the one that is cheap, and wait for
the gap to close.

You get two price series of the same length \(n\), aligned by time: \(y_t\) (the stock you trade) and \(x_t\)
(its partner).

```
hedge_ratio(y: list, x: list) -> float
spread(y: list, x: list) -> list
spread_half_life(y: list, x: list) -> float
```

- `hedge_ratio`: the OLS slope \(\hat b\) of \(y\) on \(x\) **with an intercept** \(\hat a\), fitted on all \(n\)
  points. `None` if \(n < 2\) or all the \(x_t\) are equal.
- `spread`: the residuals \(s_t = y_t - \hat a - \hat b\,x_t\), a list of length \(n\). `None` when `hedge_ratio` is.
- `spread_half_life`: fit an AR(1) to the spread **exactly as in "Fitting an AR(1)"**: regress \(s_t\) on
  \(s_{t-1}\) with an intercept over the \(n - 1\) consecutive pairs \((s_{t-1}, s_t)\), each column with its own
  mean, to get \(\hat\phi\). Return the half-life \(\ln 2 / (-\ln\hat\phi)\) in periods. `None` if the spread is
  `None`, if \(n < 3\), if that AR(1) fit is undefined (\(s_0, \dots, s_{n-2}\) all equal), or if \(\hat\phi\) is
  not strictly between 0 and 1.

### Example
```
x = [10, 11, 13, 12, 14, 15, 14, 16]
y = [24, 26, 31, 31, 34, 36, 33, 35]
hedge_ratio(y, x)        -> 2.0
spread(y, x)             -> [-1.0, -1.0, 0.0, 2.0, 1.0, 1.0, 0.0, -2.0]     # intercept 5
spread_half_life(y, x)   -> 1.0                                               # phi_hat = 0.5
```

### Follow-up: a tradable signal
The functions above fit on **all** the data, so in a backtest every past trade would use a hedge ratio estimated
from its own future. A tradable version re-estimates everything from a trailing window.

```
rolling_hedge_signal(y: list, x: list, window: int, entry_z: float) -> list    # one position per period, in {-1, 0, 1}
```

For each \(t \ge w - 1\) (\(w\) = `window`):

1. Fit the OLS line of \(y\) on \(x\) (with intercept) to the \(w\) points **ending at \(t\), inclusive**:
   indices \(t - w + 1, \dots, t\).
2. Compute the \(w\) residuals of that window and z-score the last one against them:
   \(z_t = (e_t - \bar e)/s_e\), with \(s_e\) the sample standard deviation of the \(w\) residuals (divisor
   \(w - 1\)). (\(\bar e\) is zero up to rounding.) If the window's \(x\) values are all equal, \(z_t\) is undefined.
3. Update the position \(p\), starting from \(p = 0\):

| previous \(p\) | \(z_t > \) `entry_z` | \(z_t < -\)`entry_z` | otherwise |
|---|---|---|---|
| 0 | \(-1\) | \(+1\) | 0 |
| \(+1\) | \(-1\) | \(+1\) | 0 if \(z_t \ge 0\), else \(+1\) |
| \(-1\) | \(-1\) | \(+1\) | 0 if \(z_t \le 0\), else \(-1\) |

\(+1\) means long the spread (buy \(y\), sell \(b_t\) units of \(x\)), entered when the spread is unusually low. A
position exits when the spread gets back to its mean and flips if it overshoots past the other threshold. If
\(z_t\) is undefined there is no hedge ratio to trade, so the position is 0 (and the next step starts from 0). For
\(t < w - 1\) the position is 0.

Return the list of positions, length \(n\). Position \(t\) is decided at the close of \(t\) and held over the next
period, so it may use data up to \(t\) and nothing later.

```
x = [19.1, 19.6, 20.3, 20.3, 19.4, 18.8, 19.8, 19.8, 20.2, 20.1]
y = [34.0, 34.4, 35.9, 34.8, 33.8, 33.6, 35.6, 35.3, 35.5, 36.2]
rolling_hedge_signal(y, x, 4, 1.0)   -> [0, 0, 0, 1, 1, 0, -1, -1, 1, -1]
```

From \(t = 3\) the z-scores are \(-1.154, -0.263, 0.409, 1.426, 0.114, -1.080, 1.284\): enter long, hold, exit at a
positive z, enter short, hold, flip long, flip short.

### Constraints
- \(0 \le n \le 3000\), prices between 1 and 1000, \(3 \le w \le 500\) (if \(w > n\), every position is 0),
  `entry_z` \(> 0\).
- No test with \(n \ge 3\) has \(y\) an exact linear function of \(x\), over the full sample or over any window whose
  \(x\) values vary, so the spread is never constant and \(s_e > 0\) whenever \(z_t\) is defined. No test z-score lies within
  \(10^{-6}\) of \(\pm\)`entry_z`, or within \(10^{-6}\) of 0 while a position is open, so rounding cannot flip a
  decision.
- Floats are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-8}\) near zero); positions exactly.

### What the interviewer is probing
- Do you know the minimum-variance hedge ratio is the regression slope, and that the spread of a fitted pair is
  its residual?
- Can you reuse the AR(1) machinery to turn the spread's persistence into a half-life?
- Do you see why a full-sample hedge ratio is look-ahead, and can you write a signal whose every input is dated
  at or before the decision?
