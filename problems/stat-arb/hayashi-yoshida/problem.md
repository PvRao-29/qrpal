---
title: Covariance from Asynchronous Trades
difficulty: Hard
order: 20
minutes: 40
tags: asynchronous data, hayashi-yoshida, covariance, sweep line
---
Two stocks trade at their own times. To estimate the covariance of their returns at high frequency, the usual move
is to sample both on a common grid (the last price before each grid point) and multiply returns. Hayashi and
Yoshida's estimator skips the grid altogether.

Series \(a\) has prices \(p^a_0, \dots, p^a_{n-1}\) (log prices) at strictly increasing times \(t_0 < \dots < t_{n-1}\); its
increments are \(\Delta a_i = p^a_i - p^a_{i-1}\) on the intervals \(I_i = (t_{i-1}, t_i]\), \(i = 1, \dots, n - 1\). Series
\(b\) likewise has \(\Delta b_j\) on \(J_j = (s_{j-1}, s_j]\). The **Hayashi-Yoshida** covariance is

$$\mathrm{HY} = \sum_{i}\sum_{j}\Delta a_i\,\Delta b_j\;\mathbf 1\{I_i \cap J_j \neq \emptyset\}.$$

Two half-open intervals overlap when \(t_{i-1} < s_j\) and \(s_{j-1} < t_i\) (intervals that only touch at an endpoint do not).

```
hy_cov(times_a: list, prices_a: list, times_b: list, prices_b: list) -> float
hy_corr(times_a: list, prices_a: list, times_b: list, prices_b: list) -> float
```

`hy_corr` divides by the square root of the two realised variances \(\sum_i\Delta a_i^2\) and \(\sum_j\Delta b_j^2\); `None`
if either is zero. A series with fewer than two prints has no increments (HY is then 0.0).

### Example
```
ta = [0, 2, 5, 6];  pa = [0, 1, 3, 2]          # increments 1, 2, -1 on (0,2], (2,5], (5,6]
tb = [0, 3, 4, 7];  pb = [0, 2, 1, 4]          # increments 2, -1, 3 on (0,3], (3,4], (4,7]
hy_cov(ta, pa, tb, pb)    -> 7.0               # 1*2 + 2*2 + 2*(-1) + 2*3 + (-1)*3
hy_corr(ta, pa, tb, pb)   -> 0.7637626158259734
```

### Follow-up: the grid it replaces
Return the **previous-tick** realised covariance on a sampling grid (sorted times): at each grid point \(g\), take
each series' last price at or before \(g\); drop grid points before either series' first print; then sum the products
of the two series' changes between consecutive remaining grid points (0.0 if fewer than two remain).

```
previous_tick_cov(times_a, prices_a, times_b, prices_b, grid) -> float

previous_tick_cov(ta, pa, tb, pb, [0, 2, 4, 6, 8])    -> 0.0
previous_tick_cov(ta, pa, tb, pb, [0, 8])             -> 8.0
```

### Constraints
- Times are integers (milliseconds); up to \(5 \times 10^4\) prints per series and \(10^4\) grid points. A double loop
  over all pairs of intervals is too slow for the largest hidden tests: the overlapping pairs number at most
  \(n + m\).
- Checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)).

### What the interviewer is probing
- Can you turn the overlap condition into a linear-time sweep (the intervals of \(b\) that overlap \(I_i\) form a
  contiguous run whose start only moves forward)?
- Do you see why HY needs no synchronisation: the overlaps of all pairs tile the time line, so under a Brownian
  model each piece of common time is counted once?
- Can you explain why previous-tick sampling on a fine grid biases the covariance toward zero (the Epps effect)?
