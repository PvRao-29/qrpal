---
title: Rolling Minimum
difficulty: Medium
order: 4
minutes: 20
tags: monotonic deque, sliding window
refs: MIT Quant Bible, §7.3 (a running 30-minute minimum of a price feed, left there as an exercise)
---
A trailing stop, a support level, a Donchian channel: all of them need the **lowest price over the last
`window` ticks**, refreshed at every tick. Recomputing the minimum of each window from scratch costs
`window` comparisons per tick, which is hopeless when the window is half an hour of ticks.

```
rolling_min(xs: list, window: int) -> list
```

Return the minimum of every **full** window of `window` consecutive values: element \(i\) of the result is
`min(xs[i : i + window])`, so the result has `len(xs) - window + 1` elements (and is `[]` if the window is longer
than the series). Your running time must not depend on `window`: \(O(n)\) in total.

### Example
```
rolling_min([4.0, 2.0, 12.0, 11.0, 5.0, 8.0], 3) -> [2.0, 2.0, 5.0, 5.0]
#            windows: [4, 2, 12]  [2, 12, 11]  [12, 11, 5]  [11, 5, 8]
```

### Follow-up: a window measured in time
Real ticks are not evenly spaced. Given strictly increasing timestamps and one price per timestamp, return, for
**each** tick \(i\), the lowest price among the ticks whose time lies in \((t_i - \text{horizon},\; t_i]\): the tick
itself and everything less than `horizon` before it.

```
rolling_min_time(times: list, prices: list, horizon: int) -> list
```

```
rolling_min_time([0, 10, 25, 30, 70], [5.0, 3.0, 4.0, 6.0, 9.0], 20) -> [5.0, 3.0, 3.0, 4.0, 9.0]
#  at t = 30 the window is (10, 30]: the tick at t = 10 is exactly `horizon` old and has dropped out
```

The result has one entry per tick. It must again take \(O(n)\) in total, however many ticks fall inside one
horizon.

### Constraints
- `window` \(\ge 1\); `horizon` \(\ge 1\); timestamps are strictly increasing integers; up to 300,000 values.
- Results are values taken from the input, checked to a relative tolerance of \(10^{-9}\).
- The large hidden tests use a window of 150,000 ticks on a steadily rising series. Recomputing each window, or
  rescanning whenever the current minimum drops out, is quadratic there.

### What the interviewer is probing
- Can you say which past values can never be the minimum again, and throw them away?
- Do you see why the total work is \(O(n)\) even though a single step can pop many elements (amortised analysis)?
- Do you get the window boundaries exactly right, especially the open left edge in the time-based version?
