### The idea
The variance of a sum is the sum of **all** the covariances, not just the variances. With no autocorrelation only
the \(k\) diagonal terms survive and variance grows linearly in time; autocorrelation switches the off-diagonal
terms on, and the variance ratio measures how much they add or remove.

### Derivation
**Estimator.** With \(d_t = x_t - \bar x\), \(r(\ell) = \sum_{t \ge \ell} d_t d_{t-\ell} \big/ \sum_t d_t^2\). Using
one mean and the full denominator keeps \(|r(\ell)| \le 1\) and the estimated autocovariances positive
semi-definite; the price is a shrinkage toward zero of about \((n-\ell)/n\).

**Variance of the sum.** There are \(k\) pairs at lag 0 and \(2(k-j)\) ordered pairs at lag \(j\):

$$\mathrm{Var}\Big(\sum_{i=1}^{k} r_i\Big) = v\Big[k + 2\sum_{j=1}^{k-1}(k-j)\,\rho^{\,j}\Big],
\qquad \mathrm{VR}(k) = 1 + 2\sum_{j=1}^{k-1}\Big(1 - \frac{j}{k}\Big)\rho^{\,j}.$$

Summing the two geometric-type series gives the closed form

$$\mathrm{VR}(k) = \frac{1+\rho}{1-\rho} - \frac{2\rho\,(1-\rho^{k})}{k\,(1-\rho)^2},$$

and the \(k\)-period volatility is \(\text{daily vol} \times \sqrt{k\,\mathrm{VR}(k)}\).

### Sanity checks
- \(\mathrm{VR}(1) = 1\), \(\mathrm{VR}(2) = 1 + \rho\), and \(\mathrm{VR}(k) \to (1+\rho)/(1-\rho)\) as \(k\) grows.
- A daily autocorrelation of only \(0.1\) gives \(\mathrm{VR}(252) \approx 1.22\): annual volatility is about 10.5%
  higher than \(\sqrt{252}\) scaling says, and the annualised Sharpe ratio about 9.5% lower.
- \(\rho = -0.1\) gives \(\mathrm{VR}(252) \approx 0.82\): root-time overstates risk by about 10.5%.
- For the alternating series \(1, -1, 1, -1\) the estimate is \(-3/4\), not \(-1\): three products over four squares.

### Usual mistakes
- Correlating the two shifted pieces with their own means and variances (a Pearson correlation). It is a different
  number, and the resulting autocorrelation sequence need not be positive semi-definite.
- Dividing the numerator by \(n - \ell\) and the denominator by \(n\) without saying so.
- Counting each lag once: every off-diagonal lag appears twice in the covariance matrix.
- Using the long-run limit \((1+\rho)/(1-\rho)\) for a small \(k\).

### Follow-ups an interviewer asks next
- Which way does the error go for Sharpe? (\(\mathrm{SR}_k = \mathrm{SR}_1\sqrt{k/\mathrm{VR}(k)}\): positive
  autocorrelation, e.g. smoothed or stale marks, inflates a \(\sqrt{k}\)-annualised Sharpe; negative deflates it.)
- What is the signature of momentum versus mean reversion? (\(\mathrm{VR} > 1\) with positive low-lag
  autocorrelations versus \(\mathrm{VR} < 1\); bid-ask bounce alone produces negative lag-1 autocorrelation.)
- How precise is an estimated autocorrelation? (Under no autocorrelation its standard error is about
  \(1/\sqrt{n}\), so with a year of daily data anything inside \(\pm 0.13\) is noise.)
- Why do the sample autocorrelations at lags \(1..n-1\) sum to \(-\tfrac12\)? (The deviations sum to zero; expand
  the square of that sum.)
