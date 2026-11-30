---
title: How Many Lags? The HAC Bandwidth
difficulty: Medium
order: 4
minutes: 30
tags: hac, bandwidth, long-run variance, newey-west, ar(1)
refs: Andrews, D. W. K. (1991), Heteroskedasticity and autocorrelation consistent covariance matrix estimation, Econometrica 59(3); Newey, W. K. and West, K. D. (1987), A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix, Econometrica 55(3)
---
To put a standard error on the mean of a dependent series \(u_1, \dots, u_n\) (daily P&L, a signal's hit series,
regression scores) you estimate its long-run variance \(\Omega = \sum_j \gamma_j\) and report \(\sqrt{\hat\Omega/n}\).
Summing all \(n - 1\) sample autocovariances does not work (the high lags are pure noise), so a **kernel**
down-weights them, and the **bandwidth** \(S\) says how fast. Every HAC estimator is

$$\hat\Omega = \hat g_0 + 2\sum_{j=1}^{n-1} k\!\left(\frac{j}{S}\right)\hat g_j, \qquad
\hat g_j = \frac1n\sum_{t=j+1}^{n}(u_t - \bar u)(u_{t-j} - \bar u),$$

with these kernels (`kernel_name`, and \(x \ge 0\); \(k\) is even):

| name | \(k(x)\) |
|---|---|
| `"bartlett"` | \(1 - x\) for \(x \le 1\), else 0 |
| `"parzen"` | \(1 - 6x^2 + 6x^3\) for \(x \le \tfrac12\); \(2(1-x)^3\) for \(\tfrac12 < x \le 1\); else 0 |
| `"qs"` (quadratic spectral) | \(\dfrac{25}{12\pi^2x^2}\left(\dfrac{\sin(6\pi x/5)}{6\pi x/5} - \cos(6\pi x/5)\right)\), with \(k(0) = 1\); never exactly 0 |

```
hac_lrv(u: list, kernel_name: str, bandwidth: float) -> float
```

`bandwidth` is any real \(S > 0\). With Bartlett and \(S = L + 1\) this is Newey–West with \(L\) lags.

### Part 2: Andrews' plug-in bandwidth
Too small an \(S\) leaves bias, too large adds variance. Minimising the asymptotic mean squared error of \(\hat\Omega\)
gives

$$S^* = c\,\big(\alpha(q)\,n\big)^{1/(2q+1)}, \qquad \alpha(q) = \left(\frac{\sum_{j=-\infty}^{\infty}|j|^q\gamma_j}{\sum_{j=-\infty}^{\infty}\gamma_j}\right)^2,$$

with \(q = 1\), \(c = 1.1447\) for Bartlett, and \(q = 2\) with \(c = 2.6614\) (Parzen) or \(c = 1.3221\) (QS). Use
these rounded constants exactly. \(\alpha(q)\) is unknown; Andrews' recipe fits an **AR(1)** and plugs in its
\(\gamma_j\). Derive \(\alpha(1)\) and \(\alpha(2)\) for an AR(1) with coefficient \(\rho\) (they do not depend on its
variance), then compute \(S^*\) with

$$\hat\rho = \frac{\sum_{t=2}^{n} d_t\,d_{t-1}}{\sum_{t=2}^{n} d_{t-1}^2}, \qquad d_t = u_t - \bar u$$

(least squares of \(d_t\) on \(d_{t-1}\), no intercept). Return `None` if \(n < 3\), if the denominator is 0, or if
\(|\hat\rho| \ge 1\). \(\hat\rho = 0\) gives \(S^* = 0\).

```
andrews_bandwidth(u: list, kernel_name: str) -> float
```

### Example
```
hac_lrv([1, 2, 3, 4, 5], "bartlett", 2)   -> 2.8         # g = 2, 0.8, -0.2, -0.8, -0.8
hac_lrv([1, 2, 3, 4, 5], "parzen", 2)     -> 2.4
hac_lrv([1, 2, 3, 4, 5], "bartlett", 4)   -> 2.6
hac_lrv([1, 2, 3, 4, 5], "qs", 2)         -> 3.196426532296146
andrews_bandwidth([1, 2, 3, 4, 5], "bartlett")  -> 3.5087776290436006    # rho = 2/3
andrews_bandwidth([1, 2, 3, 4, 5], "parzen")    -> 9.921484353671463
```

### Follow-up: the whole procedure
Return the standard error of \(\bar u\), \(\sqrt{\hat\Omega/n}\), with \(\hat\Omega\) from `hac_lrv` at the Andrews
bandwidth. When that bandwidth is 0, \(\hat\Omega = \hat g_0\). `None` when the bandwidth is `None`.

```
hac_auto_se(u: list, kernel_name: str) -> float
```

```
hac_auto_se([0, 0, 2, 1, 2], "parzen")    -> 0.4      # rho = 0, so S = 0 and the i.i.d. formula (divisor n)
```

### Constraints
- \(1 \le n \le 400\), \(|u_t| \le 100\), \(0 < S \le 100\). Constant series in the tests are integers.
- Checked to a relative tolerance of \(10^{-9}\) (absolute \(10^{-12}\)). The QS kernel at small \(x\) subtracts two
  numbers close to 1; keep it accurate.

### What the interviewer is probing
- Do you know why a HAC estimator needs a kernel at all, and what the bandwidth trades off?
- Can you sum \(\sum_j |j|\rho^{|j|}\) and \(\sum_j j^2\rho^{|j|}\) on the spot to get the plug-in formulas?
- Do you know the rates (\(n^{1/3}\) for Bartlett, \(n^{1/5}\) for Parzen and QS) and why a kernel with \(q = 2\) is
  better, and why these three kernels always give \(\hat\Omega \ge 0\) while flat (truncated) weights may not?
