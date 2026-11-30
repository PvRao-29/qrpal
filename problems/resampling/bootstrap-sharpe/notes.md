### The idea
A Sharpe ratio is a ratio of two moments, so it has the delta method's standard error: linearise, and the
error is the average of an **influence function**, the first-order effect of each observation on the
estimate. The bootstrap estimates the same thing without the derivative, by recomputing the statistic on
resampled data. With iid returns and \(n\) in the hundreds the two agree; when they don't, something is
non-smooth, heavy-tailed or dependent.

### Derivation
Moments \(\mu\), \(m_2 = \sigma^2\), \(m_3\), \(m_4\); \(\text{SR} = \mu/\sqrt{m_2}\). Perturbing the data by one point at \(r\) moves
\(\hat\mu\) by \((r - \mu)/n\) and \(\hat m_2\) by \(((r - \mu)^2 - m_2)/n\), so

$$\mathrm{IF}(r) = \frac{r - \mu}{\sigma} - \frac{\text{SR}}{2}\cdot\frac{(r - \mu)^2 - \sigma^2}{\sigma^2}.$$

Its variance: \(E\big[(r-\mu)^2\big]/\sigma^2 = 1\); the cross term is \(-\text{SR}\,m_3/\sigma^3 = -\gamma\,\text{SR}\); the last is
\(\frac{\text{SR}^2}{4}\cdot\frac{m_4 - m_2^2}{m_2^2} = \frac{(\kappa - 1)\text{SR}^2}{4}\). Hence

$$\mathrm{se}(\widehat{\text{SR}}) \approx \sqrt{\frac{1 - \gamma\,\text{SR} + \frac{\kappa - 1}{4}\text{SR}^2}{n}}, \qquad \text{normal returns: } \sqrt{\frac{1 + \text{SR}^2/2}{n}}.$$

With plug-in moments, \(\frac1n\sum_i \mathrm{IF}(r_i)^2\) equals the bracket exactly.

**Two strategies.** The influence functions subtract:
\(\mathrm{Var}(\widehat{\text{SR}}_1 - \widehat{\text{SR}}_2) \approx \frac1n\mathrm{Var}(\mathrm{IF}_1 - \mathrm{IF}_2)\). Equivalently (Ledoit-Wolf), the gradient of
\(f = \mu_1/\sqrt{\gamma_1 - \mu_1^2} - \mu_2/\sqrt{\gamma_2 - \mu_2^2}\) in the raw moments \((\mu_1, \mu_2, \gamma_1, \gamma_2)\) against
their \(4 \times 4\) covariance. The bootstrap must resample **dates**, applying the same indices to both series.

### Sanity checks
- Daily SR of 0.06 (about 1 a year) over 252 days: se \(\approx \sqrt{1.002/252} = 0.063\), so a year of data cannot tell
  an annual Sharpe of 1 from 0.
- Negative skew raises the error of a positive Sharpe ratio: \(-\gamma\,\text{SR} > 0\).
- A series against itself: every influence value cancels, everything is 0.
- Correlation 0.9 between two strategies cuts the se of the difference by roughly \(\sqrt{1 - 0.9} \approx 0.3\) against
  independent ones.

### Usual mistakes
- Bootstrapping the two series with **different** indices: the covariance is destroyed and the standard error
  of the difference is far too large for correlated strategies.
- Using the excess kurtosis in \((\kappa - 1)/4\); with excess kurtosis the term is \((\kappa_{ex} + 2)/4\).
- Forgetting the sign of the skewness term, or computing \(m_2\) as \(\overline{r^2} - \bar r^2\).
- Treating daily returns with volatility clustering as iid: both standard errors are then too small. A
  block bootstrap, or a HAC estimate of \(\mathrm{Var}(\mathrm{IF})\), fixes that.

### Follow-ups an interviewer asks next
- *What does the bootstrap bias tell you?* \(\widehat{\text{SR}}\) is biased upward in small samples (the \(1/\hat\sigma\) factor is convex);
  the bootstrap bias estimates that \(O(1/n)\) term.
- *How would you test SR\(_1\) = SR\(_2\)?* Studentise: bootstrap \((\Delta^* - \hat\Delta)/\mathrm{se}^*\), or use the delta-method
  \(z\)-statistic with a HAC variance, as Ledoit and Wolf recommend.
- *Annualising?* Multiply SR and its standard error by \(\sqrt{252}\) for daily iid returns; with autocorrelation the
  scaling is wrong (Lo's correction).
- *How does this relate to the probabilistic Sharpe ratio?* PSR is this standard error plugged into a normal
  probability.
