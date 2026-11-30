---
title: Returns and Lags
difficulty: Easy
order: 1
minutes: 10
tags: returns, look-ahead, forecasting
refs: Max Dama on Automated Trading, §5.3 (Pitfalls: Timetravel); Palomar, Backtesting Portfolios (look-ahead bias: be certain about the timestamp of each data point)
---
Every research pipeline starts the same way: turn closing prices into returns and line them up with the signals
that are supposed to predict them. Most backtests that look too good are wrong at this step, by one index.

You get closing prices \(P_0, P_1, \dots, P_{n-1}\), one per period, all positive. The convention for this whole
problem: **every number is stored at the index of the time it becomes known.** The return of period \(t\) runs from
close \(t-1\) to close \(t\), so it is known at close \(t\) and lives at index \(t\). Index 0 has no previous price.

```
simple_returns(prices: list) -> list   # out[t] = P_t / P_{t-1} - 1 for t >= 1; out[0] = None
log_returns(prices: list) -> list      # out[t] = ln(P_t / P_{t-1})  for t >= 1; out[0] = None
lagged(xs: list, k: int) -> list       # out[t] = xs[t - k] for t >= k;          out[t] = None for t < k
```

All three return a list of the **same length as the input** (`[]` for empty input). `lagged` takes any list,
including one that already contains `None` entries (copy them across like any other value), and an integer
\(k \ge 0\); \(k = 0\) returns an unchanged copy, and \(k \ge n\) gives all `None`. "Lagged by \(k\)" means that at
time \(t\) you see the value from \(k\) periods earlier, which is all you could have seen.

### Example
```
simple_returns([100, 110, 99, 121])   -> [None, 0.1, -0.1, 0.2222222222222222]
log_returns([100, 200, 100])          -> [None, 0.6931471805599453, -0.6931471805599453]
lagged([5, 6, 7, 8], 1)               -> [None, 5, 6, 7]
lagged([None, 0.1, -0.1], 1)          -> [None, None, 0.1]
lagged([5, 6, 7, 8], 0)               -> [5, 6, 7, 8]
```

Floats are shown rounded: \(110/100 - 1\) is `0.10000000000000009` in floating point, which passes.

### Follow-up: the target
A signal computed at close \(t\) is meant to predict what happens **after** \(t\). Return the \(h\)-period
forward simple return, aligned to the time the prediction is made:

```
forward_returns(prices: list, h: int) -> list   # out[t] = P_{t+h} / P_t - 1 when t + h <= n - 1, else None
```

The last \(h\) entries are `None` (their future is not in the data). \(h \ge 1\); \(h \ge n\) gives all `None`.

```
forward_returns([100, 110, 99, 121], 1)   -> [0.1, -0.1, 0.2222222222222222, None]
forward_returns([100, 110, 99, 121], 2)   -> [-0.01, 0.1, None, None]
```

### Constraints
- \(0 \le n \le 10^4\), \(0.01 \le P_t \le 10^5\), \(0 \le k \le 10^4\), \(1 \le h \le 10^4\).
- Numbers are checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\) near zero); `None` must be
  `None`, and the length must match.

### What the interviewer is probing
- Do you keep one explicit timestamp convention, so that a return, its lag and its forward return can never be
  confused?
- Do you compound simple returns over several periods and add log returns, and know which one to use where?
- Can you say exactly which shift turns a backtest into look-ahead, and why a one-index error is the most common
  way it happens?
