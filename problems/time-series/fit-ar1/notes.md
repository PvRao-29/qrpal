### The idea
An AR(1) is a simple linear regression in disguise: the response is the series, the regressor is the same series
shifted by one step. Build the \(m = n - 1\) pairs \((x_{t-1}, x_t)\) and everything else is the slope, intercept and
standard-error formulas of a straight-line fit.

### Derivation
Let \(z_t = x_{t-1}\) (values \(x_0..x_{n-2}\)) and \(y_t = x_t\) (values \(x_1..x_{n-1}\)), with means \(\bar z\)
and \(\bar y\). Minimising \(\sum (y_t - c - \phi z_t)^2\) gives

$$\hat\phi = \frac{\sum (z_t - \bar z)(y_t - \bar y)}{\sum (z_t - \bar z)^2}, \qquad \hat c = \bar y - \hat\phi\,\bar z .$$

Residuals \(e_t = y_t - \hat c - \hat\phi z_t\). Two parameters were estimated, so

$$s^2 = \frac{\sum e_t^2}{m - 2}, \qquad \mathrm{se}(\hat\phi) = \frac{s}{\sqrt{\sum (z_t - \bar z)^2}}, \qquad t = \frac{\hat\phi - 1}{\mathrm{se}(\hat\phi)} .$$

For `[1, 2, 2, 3]`: \(\bar z = 5/3\), \(\bar y = 7/3\), \(S_{zz} = 2/3\), \(S_{zy} = 1/3\), so \(\hat\phi = 0.5\),
\(\hat c = 1.5\); residuals \(0, -0.5, 0.5\); \(s = \sqrt{0.5}\); \(t = -0.5/\sqrt{0.75} = -0.577\).

### Sanity checks
- \(\hat\mu = \hat c/(1 - \hat\phi)\) should be close to the sample mean, and \(\ln 2 / (-\ln\hat\phi)\) is the
  implied half-life.
- **The t-statistic is not Student's t.** Under the null \(\phi = 1\) the regressor is a random walk, and the
  statistic follows the Dickey-Fuller distribution, which is shifted left. With an intercept the 5% critical value
  is about \(-2.86\) (1%: \(-3.43\)), not \(-1.65\). A pure random walk produces \(t < -1.65\) almost half the time.
- **\(\hat\phi\) is biased downward:** \(E[\hat\phi] - \phi \approx -(1 + 3\phi)/n\). With \(\phi = 0.9\) and
  \(n = 50\) the average estimate is about 0.82, so short samples look more mean-reverting than they are.

### Usual mistakes
- Using the overall mean (and the full-sample sum of squares) for both columns. That is the lag-1 sample
  autocorrelation, a different estimator from the OLS slope.
- Dropping the intercept, which forces the long-run mean to be zero.
- Dividing the residual sum of squares by \(n\) or \(m - 1\) instead of \(m - 2\).
- Testing \(\hat\phi\) against 0. The interesting null for mean reversion is \(\phi = 1\).

### Follow-ups an interviewer asks next
- Why does the usual t-table fail here? (The regressor is non-stationary under the null, so \(\sum z_t^2\) grows
  like \(n^2\) and the limit is a functional of Brownian motion.)
- Residuals look autocorrelated; now what? (Add lagged differences: the augmented Dickey-Fuller regression.)
- How would you trade a fitted \(\hat\phi = 0.9\)? (Bet on reversion to \(\hat\mu\) with a 6.6-step half-life, but
  haircut it for the bias and for costs.)
- Is OLS the maximum-likelihood estimator? (Yes, conditional on \(x_0\), with Gaussian shocks.)
