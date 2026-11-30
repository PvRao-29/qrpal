---
title: Overlapping Returns
difficulty: Easy
order: 2
minutes: 15
tags: overlapping returns, hansen-hodrick, autocovariance, standard error
refs: Hansen, L. P. and Hodrick, R. J. (1980), Forward exchange rates as optimal predictors of future spot rates: an econometric analysis, Journal of Political Economy 88(5)
---
You want to study monthly returns but only have ten years of data: 120 non-overlapping months. The usual trick is
to use **every** 21-day window, one starting on each day, which gives about 2,500 "monthly" returns. They are not
2,500 independent observations. How much do they really overlap, and how should you compute a standard error?

Daily returns \(r_1, \dots, r_T\) are **i.i.d.** with variance \(\sigma^2\). The overlapping \(h\)-period returns are

$$R_t = r_t + r_{t+1} + \dots + r_{t+h-1}, \qquad t = 1, \dots, m, \qquad m = T - h + 1 .$$

```
overlap_sum_variance(T: int, h: int, sigma: float) -> float    # Var(R_1 + ... + R_m)
overlap_variance_factor(T: int, h: int) -> float               # see below
```

- `overlap_sum_variance`: the exact variance of the sum of all \(m\) overlapping returns.
- `overlap_variance_factor`: the exact ratio
  $$\frac{\mathrm{Var}(\bar R)}{\mathrm{Var}(R_1)/m}, \qquad \bar R = \frac1m\sum_{t=1}^m R_t,$$
  i.e. how many times larger the variance of the average \(h\)-period return is than it would be if the \(m\)
  windows were independent. (It does not depend on \(\sigma\).)

Both return `None` when \(h > T\) (no complete window).

### Example
```
overlap_sum_variance(3, 2, 1.0)     -> 6.0        # (r1 + r2) + (r2 + r3) = r1 + 2 r2 + r3
overlap_sum_variance(5, 3, 0.5)     -> 4.75
overlap_variance_factor(3, 2)       -> 1.5
overlap_variance_factor(250, 1)     -> 1.0        # one-day windows do not overlap
overlap_variance_factor(2520, 21)   -> 20.941333333333333
```

The last line is the opening question: the i.i.d. formula understates the variance of the average monthly return
by a factor of about 21, so its t-statistic is about \(\sqrt{21} \approx 4.6\) times too large.

### Follow-up: the Hansen–Hodrick standard error
Real returns are not i.i.d., so estimate the standard error from the data. Overlap alone makes \(R_t\) and
\(R_{t+j}\) share days only when \(|j| < h\), so Hansen and Hodrick keep the sample autocovariances of \(R\) up to
lag \(h - 1\), all with **weight 1**. Build the \(m\) overlapping returns from the daily list `r` (\(T\) = `len(r)`),
then with \(u_t = R_t - \bar R\) and divisor \(m\) at every lag,

$$\hat g_j = \frac1m\sum_{t=j+1}^{m} u_t\,u_{t-j}, \qquad
\hat S = \hat g_0 + 2\sum_{j=1}^{h-1}\hat g_j, \qquad \mathrm{se}(\bar R) = \sqrt{\hat S / m}.$$

Lags \(j \ge m\) have no terms. Return `None` when \(h > T\) or when \(\hat S \le 0\) (flat weights can make it
negative; a constant \(R\), including \(m = 1\), gives exactly 0).

```
hansen_hodrick_se(r: list, h: int) -> float
```

```
hansen_hodrick_se([1, 2, 3, 4], 2)        -> 0.9428090415820634     # R = 3, 5, 7: g0 = 8/3, g1 = 0
hansen_hodrick_se([1, 2, 3, 4], 1)        -> 0.5590169943749475     # sqrt(1.25 / 4)
hansen_hodrick_se([1, 0, -1, 2, -3], 2)   -> None                   # R = 1, -1, 1, -1: S = -1/2
```

### Constraints
- Part 1: \(1 \le h\), \(1 \le T \le 10^{12}\) (integers; one test has \(T = 10^{12}\) and \(h = 250{,}000\), so loop over
  neither days nor windows), \(\sigma > 0\).
- Follow-up: \(T \le 3000\), \(h \le 60\), \(|r_t| \le 10\). Data with \(\hat S = 0\) in the tests are integers.
- Checked to a relative tolerance of \(10^{-9}\).

### What the interviewer is probing
- Can you write the sum of overlapping windows as a weighted sum of the daily returns and count the weights?
- Do you know the rule of thumb (overlap inflates the variance of the mean by about \(h\)) and where it fails
  (\(h\) comparable with \(T\))?
- Do you know why the Hansen–Hodrick estimator stops at lag \(h - 1\), and why its flat weights can give a negative
  variance where Newey–West's cannot?
