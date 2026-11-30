## Why this matters
Almost nothing a quant researcher measures is i.i.d.: signals are persistent, P&L marks are stale, returns are
built from overlapping windows, volatility clusters. Every standard error, t-statistic and Sharpe-ratio
confidence interval quietly assumes independence unless you fix it. This topic is how you fix it, and how to
recognise the cases (spurious regressions, persistent predictors) where no fix to the standard error is enough.

## From zero

**Autocovariance.** For a stationary series (mean, variance and lagged covariances the same at every date),
\(\gamma_k = \mathrm{Cov}(x_t, x_{t+k})\) and \(\rho_k = \gamma_k/\gamma_0\). Positive \(\rho_k\): today's value tells you
about tomorrow's, so tomorrow's observation is partly old news.

**The variance of a mean, by counting pairs.** \(\mathrm{Var}(\bar x) = \frac{1}{n^2}\sum_{s,t}\mathrm{Cov}(x_s, x_t)\): all
\(n^2\) entries of the covariance matrix, not just the diagonal. There are \(n - k\) pairs at lag \(k\) on each side of
the diagonal, so
$$\mathrm{Var}(\bar x) = \frac{\gamma_0}{n}\Big[1 + 2\sum_{k=1}^{n-1}\Big(1 - \frac kn\Big)\rho_k\Big].$$
The bracket is the price of dependence. Tiny example: two observations with correlation \(\rho\) have
\(\mathrm{Var}(\bar x) = \frac{\gamma_0}{2}(1 + \rho)\). With \(\rho = 1\) the second observation adds nothing.

**Effective sample size.** \(n_{\text{eff}}\) is the number of independent draws with the same precision:
\(\gamma_0/n_{\text{eff}} = \mathrm{Var}(\bar x)\), i.e. \(n\) divided by the bracket. Negative autocorrelation makes
\(n_{\text{eff}} > n\): errors that alternate cancel in an average.

**Long-run variance.** As \(n\) grows, \(n\,\mathrm{Var}(\bar x) \to \Omega = \sum_{k=-\infty}^{\infty}\gamma_k\) (when the sum
converges). \(\Omega\), not \(\gamma_0\), is what goes under the square root of a long-horizon standard error. For a
linear process \(x_t = \sum_j\psi_j\varepsilon_{t-j}\), \(\Omega = \sigma^2(\sum_j\psi_j)^2\): only the **total** effect of a
shock matters. In the frequency domain, the spectral density \(f(\omega) = \frac1{2\pi}\sum_k\gamma_k e^{-ik\omega}\) has
\(\Omega = 2\pi f(0)\): averages are noisy when the series has power at low frequencies.

**Estimating \(\Omega\).** Plugging all \(n - 1\) sample autocovariances into \(\sum_k\hat\gamma_k\) fails: each high-lag
\(\hat\gamma_k\) is pure noise, and their sum does not settle down. A **HAC** (heteroskedasticity and autocorrelation
consistent) estimator down-weights them with a kernel, \(\hat\Omega = \sum_k k(k/S)\hat\gamma_k\), where the
**bandwidth** \(S\) grows slowly with \(n\). The kernel matters: a well-chosen one keeps \(\hat\Omega \ge 0\) for any data.
The bandwidth is a bias-variance trade-off: too small cuts off real autocovariance, too large lets in noise.

**Bootstrapping dependent data.** The ordinary bootstrap resamples single observations, so it reproduces
\(\gamma_0\) and forgets every \(\gamma_k\): its standard errors are the i.i.d. ones. Resampling **blocks** of consecutive
observations keeps the short-range dependence inside each block. The block length plays the role of the bandwidth.
Some versions use fixed blocks, some wrap the series around a circle, some draw random block lengths.

**Persistent regressors.** Two different problems appear when the data are close to a unit root. In a
**spurious regression** both sides wander; the residuals inherit the wander, and the reported standard errors
assume they do not. In a **predictive regression** on a persistent predictor whose shocks move with returns, the
slope itself is biased in small samples, because OLS needs the regressor to be unrelated to errors at *all* dates,
not just earlier ones. Recall that the AR(1) coefficient estimated by OLS is biased downward in short samples;
anything correlated with that estimate inherits the bias.

## The moves
1. **Variance of a sum = sum of the covariance matrix.** Count how many pairs sit at each lag.
2. **Rewrite sums of windows as weighted sums of the underlying shocks.** Overlapping windows, random walks and
   block sums all become \(\sum_s c_s\varepsilon_s\), with variance \(\sigma^2\sum_s c_s^2\) when the shocks are i.i.d.
3. **Linear process \(\Rightarrow\) evaluate the lag polynomial at 1.** Long-run quantities only see \(\psi(1)\).
4. **Expectation of a quadratic form:** \(E[y'Ny] = \mathrm{tr}(N\,\mathrm{Cov}(y))\) for mean-zero \(y\). Residual sums of
   squares, sample variances and HAC estimators are all quadratic forms.
5. **Resampling as a Markov chain.** Exact bootstrap moments come from the chain's transition rules, not from
   simulation: ask what has to happen between two positions for them to be related.
6. **Project one shock on another.** When two equations share correlated shocks, write \(u = \gamma v + e\) with \(e\)
   unrelated to \(v\), and substitute.
7. **Watch the numerics near a unit root.** Closed forms with \((1-\phi)^2\) in a denominator cancel catastrophically;
   switch to a direct sum or rearrange into terms of one sign.

## Worked example
A strategy's daily P&L has lag-1 autocorrelation \(\rho_1 = 0.2\) (stale marks on illiquid positions) and none
beyond. You have \(n = 250\) days and a naive annualised Sharpe ratio of 1.5. How far off is the naive standard error?

The bracket is \(1 + 2(1 - \tfrac{1}{250})(0.2) = 1.3984\), so \(n_{\text{eff}} = 250/1.3984 \approx 179\). The standard error
of the mean P&L is \(\sqrt{1.398} \approx 1.18\) times the naive one; the t-statistic of the mean (about
\(1.5 \times \sqrt{250/252} \approx 1.49\) for one year) drops to about \(1.27\). Notice also what happens to the Sharpe
ratio itself: the annual variance is \(250\gamma_0 \times 1.398\), so \(\sqrt{252}\) scaling overstated the annualised
Sharpe ratio by the same factor 1.18, from about 1.27 to 1.5. Stale marks make a strategy look both better and
more certain than it is.

## Common traps
- Quoting the large-\(n\) formula for a small sample, or a small-sample formula without its \(1 - k/n\) weights.
- Treating overlapping \(h\)-day returns as independent observations: t-statistics about \(\sqrt h\) too large.
- Summing all sample autocovariances to estimate \(\Omega\), or using flat weights and getting a negative variance.
- Confusing the number of lags \(L\) with the bandwidth \(S\) (Newey–West's \(1 - j/(L+1)\) is a Bartlett kernel with
  \(S = L + 1\)).
- Using the i.i.d. bootstrap on dependent data; centring a moving-block bootstrap at \(\bar x\).
- Believing a high \(R^2\) between two trending prices; believing a "predetermined" regressor guarantees an
  unbiased slope.
- Losing all your digits near \(\phi = 1\) with a formula that is exact on paper.

## Reading plan
1. Newey and West (1987): short, and the source of the Bartlett-weighted estimator and why it stays non-negative.
2. Andrews (1991): the asymptotic MSE of kernel estimators, the optimal bandwidth rates and the AR(1) plug-in rule.
3. Hansen and Hodrick (1980): why overlapping forecasts give MA errors, and the truncated estimator that follows.
4. Künsch (1989), then Politis and Romano (1994): the moving-block bootstrap and the stationary bootstrap.
5. Granger and Newbold (1974) for the simulation evidence on spurious regressions, then Phillips (1986) for why
   the t-statistic diverges.
6. Stambaugh (1999): the bias of predictive regressions; Kendall (1954) for the AR(1) bias it builds on.
