### The idea
A pooled regression of all stock-periods treats every observation as independent, but stocks in the same period
share shocks, so its standard errors are far too small. Fama-MacBeth sidesteps the problem: each period's
cross-sectional slope is the return of a long-short portfolio that loads on the characteristic, and the T slopes
are (roughly) independent over time. The premium is their mean and its uncertainty comes from their spread.

### Derivation
- Period \(t\): \(\hat\lambda_t = (X_t^\top X_t)^{-1}X_t^\top r_t\). Each slope is \(w_t^\top r_t\) for portfolio weights
  \(w_t\) (rows of \((X^\top X)^{-1}X^\top\)): a characteristic-mimicking portfolio with unit exposure to its own
  characteristic and zero to the others.
- Mean and \(t = \bar\lambda\sqrt{T'}/s_\lambda\): a one-sample t-test on the slope series.
- Newey-West: \(\mathrm{Var}(\bar\lambda) = \frac1{T'}\sum_{|l| < T'}(1 - |l|/T')\gamma_l \approx
  \frac1{T'}(\gamma_0 + 2\sum_l\gamma_l)\), truncated and down-weighted (Bartlett) so it stays positive.
- Example: slopes 1, 3, 2: \(\bar\lambda = 2\), \(s = 1\), \(t = 2\sqrt3\). With one Newey-West lag: \(d = (-1, 1, 0)\),
  \(\gamma_0 = 2/3\), \(\gamma_1 = -1/3\), variance \((2/3 - 1/3)/3 = 1/9\), \(t = 6\) (negative autocorrelation shrinks
  the standard error).

### Sanity checks
- With no characteristics the intercepts are the equal-weighted market returns, and the t-test is that of the mean
  market return.
- Adding a constant to all returns in a period moves only that period's intercept.
- Rescaling a characteristic rescales its premium, not its t-statistic.

### Usual mistakes
- Using exposures measured at the same time as the returns (look-ahead): the characteristic must be known before.
- Dropping periods silently: say how many were kept.
- Reporting pooled-OLS t-statistics for a characteristic premium.
- Ignoring the errors-in-variables problem when the characteristics are estimated betas (Shanken correction).

### Follow-ups an interviewer asks next
- *Why not just sort into portfolios?* Sorting (see "Top Minus Bottom") is non-parametric and robust to outliers;
  Fama-MacBeth controls for several characteristics at once.
- *Weighted regressions?* Weighting by market cap or by inverse idiosyncratic variance changes what the slopes mean
  (premium in big stocks versus all stocks).
- *How many lags for Newey-West?* A rule of thumb is about \(T^{1/4}\); with overlapping \(h\)-period returns at least
  \(h - 1\).
