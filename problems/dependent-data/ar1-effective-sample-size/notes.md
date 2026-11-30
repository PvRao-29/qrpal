### The idea
The variance of a mean is the average of **all** \(n^2\) covariances between the observations, not just the \(n\)
variances on the diagonal. Positive dependence adds the off-diagonal terms, so the mean is noisier than
\(\gamma_0/n\) says; the effective sample size is \(n\) divided by how much they add.

### Derivation
$$\mathrm{Var}(\bar x) = \frac{1}{n^2}\sum_{s,t}\gamma_0\,\phi^{|s-t|} = \frac{\gamma_0}{n}\,D_n, \qquad
D_n = 1 + 2\sum_{k=1}^{n-1}\Big(1 - \frac kn\Big)\phi^k,$$
since \(n - k\) pairs sit at lag \(k\) on each side of the diagonal. The two geometric sums
\(\sum \phi^k\) and \(\sum k\phi^k\) give
$$D_n = \frac{1+\phi}{1-\phi} - \frac{2\phi\,(1-\phi^n)}{n\,(1-\phi)^2}, \qquad \gamma_0 = \frac{\sigma^2}{1-\phi^2}, \qquad n_{\text{eff}} = \frac{n}{D_n}.$$
As \(n\to\infty\) the second term dies and \(n_{\text{eff}}/n \to (1-\phi)/(1+\phi)\).

For the follow-up, \(\sum_t (x_t - \bar x)^2 = \sum_t (x_t - \mu)^2 - n(\bar x - \mu)^2\), so
\(E[s^2] = \gamma_0\,(n - D_n)/(n-1)\): the sample variance is biased **down**, because \(\bar x\) follows the slow
wander of the series. The ratio asked for is \(\sqrt{D_n (n-1)/(n - D_n)}\), which tends to
\(\sqrt{(1+\phi)/(1-\phi)}\).

### Sanity checks
- \(\phi = 0\): \(D_n = 1\), \(n_{\text{eff}} = n\), ratio 1.
- \(\phi = 0.9\): each observation is worth \(1/19\) of an independent one; t-statistics computed as if i.i.d. are
  \(\sqrt{19} \approx 4.4\) times too big. \(\phi = 0.3\) on a year of daily data: 252 days are worth about 136.
- \(\phi \to 1\): every observation is the same number, \(n_{\text{eff}} \to 1\), and \(E[s^2] \to 0\): the naive
  standard error goes to zero while the true one stays at \(\sqrt{\gamma_0}\).
- \(\phi < 0\): \(n_{\text{eff}} > n\). Errors that alternate cancel in the mean (bid-ask bounce in returns does this).

### Usual mistakes
- Using \((1-\phi)/(1+\phi)\) at small \(n\). At \(n = 2\), \(\phi = 0.5\) it says \(2/3\); the truth is \(4/3\).
- Counting \(n\) pairs at every lag (forgetting the \(1 - k/n\)), or forgetting the factor 2.
- Using \(\sigma^2\) (the shock variance) where \(\gamma_0\) belongs.
- Numerics near \(\phi = 1\): with \(\phi = 1 - 10^{-8}\) and \(n = 4\), both terms of the closed form are about
  \(2\times 10^8\) and their difference is about 4, so eight digits are gone. When \(n(1-\phi)\) is small, sum the
  lags directly (there are few of them); and write \(n - D_n = \frac2n\sum_k (n-k)(1-\phi^k)\) with
  \(1 - \phi^k\) from `expm1`, instead of subtracting.

### Follow-ups an interviewer asks next
- *General autocorrelations?* \(D_n = 1 + 2\sum_{k<n}(1-k/n)\rho_k\), and \(D_\infty = \sum_k \rho_k\): the long-run
  variance over \(\gamma_0\). That is what a HAC estimator estimates.
- *Your Sharpe ratio is computed from 5 years of daily returns with lag-1 autocorrelation 0.1. How much do you
  trust its standard error?* Inflate it by about \(\sqrt{1.1/0.9} \approx 1.1\).
- *How many minutes of a \(\phi = 0.99\) signal to match 1,000 independent draws?* About \(199{,}000\).
- *Is the bias of \(s^2\) a problem in practice?* Only when \(n_{\text{eff}}\) is small: its relative size is about
  \(D_n/n = 1/n_{\text{eff}}\).
