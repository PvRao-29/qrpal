---
title: Top Minus Bottom
difficulty: Medium
order: 17
minutes: 20
tags: quantile portfolios, cross-sectional, ranks, t-statistic
---
The standard first look at a cross-sectional signal: every period, sort the stocks into \(q\) buckets by the signal,
buy the top bucket, sell the bottom one, and see whether that spread portfolio makes money on average.
`signals[t][i]` and `returns[t][i]` are stock \(i\)'s signal and its **next** return in period \(t\) (already aligned);
either may be `None`.

**Bucket rule.** Among the \(n\) present values, give each its average rank \(r\) (1 = smallest, ties get the average
of the ranks they span) and put it in bucket \(\lfloor q(r - 1)/n\rfloor\), numbered \(0\) (lowest) to \(q - 1\). Tied values
therefore always share a bucket.

```
quantile_buckets(signal: list, q: int) -> list                   # bucket per value, None for missing
quantile_spread(signals: list, returns: list, q: int) -> list    # one spread per period
```

For `quantile_spread`, each period first keeps the stocks that have **both** a signal and a return, then buckets
them. The spread is the equal-weighted mean return of bucket \(q - 1\) minus that of bucket 0, or `None` if either is
empty.

### Example
```
quantile_buckets([0.3, -0.1, 0.5, 0.2, None, 0.9, -0.4], 3)   -> [1, 0, 2, 1, None, 2, 0]
quantile_buckets([1, 1, 1, 2], 2)                              -> [0, 0, 0, 1]

S = [[0.3, -0.1, 0.5, 0.2, None, 0.9, -0.4], [1, 2, 3, 4, 5, 6, 7]]
R = [[0.01, -0.02, 0.03, 0.0, 0.05, 0.02, -0.01], [0.01, 0.0, -0.01, 0.02, 0.01, 0.03, 0.04]]
quantile_spread(S, R, 3)    -> [0.04, 0.035]
```

In the second period, seven names in three buckets get 3, 2 and 2 names (ranks 1-3, 4-5, 6-7).

### Follow-up: is it significant?
Return the mean of the periods' spreads (skipping `None`) and its t-statistic, mean over
\(s/\sqrt T\) with \(s\) the **sample** standard deviation of the \(T\) spreads. `None` if fewer than two periods have a
spread, or if they are all equal.

```
spread_summary(signals: list, returns: list, q: int) -> list     # [mean, t]

spread_summary(S, R, 3)     -> [0.0375, 15.0]
```

### Constraints
- \(T \le 120\), \(N \le 300\), \(2 \le q \le 10\). Signals and returns have at most 5 decimals; ties are exact.
- Buckets are checked exactly; spreads to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you implement a bucket rule with ties and uneven bucket sizes exactly as specified, and filter missing data
  before ranking?
- Do you know what the spread portfolio measures (a non-parametric premium, robust to outliers) and what it
  ignores (the middle buckets, costs, exposures to other factors)?
- Do you remember that a t-statistic on a handful of periods, or on a signal chosen from many, means little?
