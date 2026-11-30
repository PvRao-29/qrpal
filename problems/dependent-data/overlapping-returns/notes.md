### The idea
Every overlapping window is a sum of daily returns, so the sum of all the windows is a weighted sum of the daily
returns: day \(s\) counts once for every window that contains it. With i.i.d. days, the variance is \(\sigma^2\)
times the sum of the squared counts. No covariance matrix needed.

### Derivation
Let \(a = \min(m, h)\) and \(b = \max(m, h)\). Walking along the \(T = m + h - 1\) days, the count \(c_s\) climbs
\(1, 2, \dots, a-1\), stays at \(a\) for \(b - a + 1\) days, and falls back to 1. So

$$\mathrm{Var}\Big(\sum_t R_t\Big) = \sigma^2\sum_s c_s^2 = \sigma^2\Big[\frac{(a-1)a(2a-1)}{3} + (b-a+1)\,a^2\Big].$$

The same by lags: \(\mathrm{Cov}(R_t, R_{t+j}) = \sigma^2\max(h - |j|, 0)\), with \(m - |j|\) pairs at lag \(j\), so
the sum is \(\sigma^2\sum_{|j|<a}(m-|j|)(h-|j|)\). The factor is \(\sum_s c_s^2/(mh)\); when \(m \ge h\) it is exactly
\(h - (h^2 - 1)/(3m)\), which tends to \(h\).

**Hansen–Hodrick.** The overlap makes \(R_t\) a moving average of order \(h - 1\): its autocovariances vanish beyond
lag \(h - 1\). The long-run variance of \(R\) is therefore exactly \(g_0 + 2\sum_{j=1}^{h-1} g_j\), and plugging in
sample autocovariances gives \(\hat S\), and \(\mathrm{Var}(\bar R) \approx \hat S/m\). In a regression of \(R_t\) on
a predictor the same truncated sum is applied to the products \(x_t u_t\).

### Sanity checks
- \(h = 1\): no overlap, factor 1. \(h = T\): a single window, factor 1.
- Ten years of daily data, 21-day windows: factor 20.94, so the 2,500 windows carry about as much information
  about the mean as 120 independent months. That is no coincidence: \(\bar R\) is almost exactly \(h\) times the
  mean daily return, which you could have estimated from the daily data directly.
- The result is symmetric in \(m\) and \(h\): 3 windows of 7 days give the same sum of squared counts as 7 windows
  of 3 days.

### Usual mistakes
- Treating \(m\) overlapping returns as \(m\) observations: t-statistics \(\sqrt h\) too large. This is how a lot of
  long-horizon predictability "evidence" was manufactured.
- Using \(h\) lags instead of \(h - 1\), or Bartlett weights \(1 - j/h\) and calling it Hansen–Hodrick (that is
  Newey–West with \(h - 1\) lags; it is always \(\ge 0\) but is biased down by the taper).
- A negative \(\hat S\) square-rooted, or silently replaced by its absolute value.
- Building each window with a fresh loop over \(h\) days when \(T\) is large: use running sums or the closed form.

### Follow-ups an interviewer asks next
- *Why not just use non-overlapping returns?* For the mean they lose nothing (see above). For regression slopes the
  overlapping version uses every start date, so it is somewhat more precise and does not depend on an arbitrary one.
- *What fixes the negative variance?* Bartlett (Newey–West) weights, which make the estimate a sum of squares; or
  Hodrick's (1992) reverse regression, which rewrites the long-horizon test in terms of one-period returns.
- *With overlapping regressions, which bias should worry you more than the standard error?* The small-sample bias of
  the slope when the predictor is persistent (Stambaugh), which grows with the horizon too.
