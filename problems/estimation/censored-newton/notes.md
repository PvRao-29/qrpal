### The idea
A censored observation is not missing data: "still alive at \(t\)" is information, and the likelihood says exactly how
much. Failures contribute the density \(f(t)\), survivors the survival function \(S(t)\). For the exponential the
maximiser is in closed form (failures over total time on test). For the Weibull it is not, but the scale can be
profiled out, leaving a one-dimensional equation for the shape that is monotone, so Newton's method with a
bisection safeguard always converges. The curvature of the log-likelihood at the maximum (the observed
information) gives the standard errors.

### Derivation
**Exponential.** \(\ell(r) = d\log r - r\sum_i t_i\), so \(\hat r = d/\sum t_i\) and \(-\ell''(\hat r) = d/\hat r^2\), giving
\(\mathrm{se} = \hat r/\sqrt d\). The precision depends on the number of failures, not on the number of units.

**Weibull.** With \(\eta = \log\lambda\), \(u_i = \log t_i - \eta\), \(w_i = e^{ku_i} = (t_i/\lambda)^k\):

$$\ell = \sum_{\text{obs}}\big(\log k + (k-1)u_i - \eta\big) - \sum_{\text{all}} w_i, \qquad \partial_\eta\ell = k\Big(\sum w_i - d\Big), \qquad \partial_k\ell = \frac dk + \sum_{\text{obs}} u_i - \sum w_iu_i.$$

The first gives \(\lambda^k = \sum t_i^k/d\). Substituting into the second gives the profile score

$$g(k) = \frac dk + \sum_{\text{obs}}\log t_i - d\,\frac{\sum t_i^k\log t_i}{\sum t_i^k},$$

with \(g'(k) = -d/k^2 - d\,\mathrm{Var}_w(\log t) < 0\): one root, Newton step \(g/|g'|\). As \(k \to \infty\) the weighted mean of
\(\log t\) tends to the largest \(\log t\), so a root exists unless every failure happened at the largest time recorded.

**Standard errors.** At the MLE (\(\sum w = d\)) the observed information in \((k, \eta)\) is
\(J = \begin{pmatrix} d/k^2 + \sum wu^2 & -k\sum wu \\ -k\sum wu & k^2 d\end{pmatrix}\); the covariance is \(J^{-1}\), and
\(\mathrm{se}(\hat\lambda) = \hat\lambda\,\mathrm{se}(\hat\eta)\) (the delta method is exact for observed information at a point where
the score is zero).

### Sanity checks
- Failures at 2 and 5 and a unit still running at 3: \(\hat r = 2/10\). Ignoring the survivor would give \(2/7\), too
  high: dropping censored units biases failure rates upwards.
- Shape 1 is the exponential; a shape far above 1 means failures cluster in time (wear-out), below 1 that early
  failures dominate.
- Failures at 1 and \(e\): \(\hat k\) solves \(k\tanh(k/2) = 2\), \(\hat k = 2.399\).
- Data clustered within \(\pm5\%\) give a shape near 35, whatever the time unit: rescaling the times rescales \(\hat\lambda\)
  only.

### Usual mistakes
- Treating censored times as failures (biases the rate up) or dropping them (also biases it up).
- Forming \(t^k\) directly: \(10^{30}\) to the 35th overflows. Work with \(e^{k(\log t - \max\log t)}\).
- Plain Newton on \((k, \lambda)\) from a poor start: it can step to a negative shape. Profile, and keep a bracket.
- Reporting the expected (Fisher) information of an uncensored sample: with censoring the expected information
  depends on the censoring scheme, which is why the observed information is used.
- Missing the no-MLE case (every failure at the longest time), where the iteration runs off to infinity.

### Follow-ups an interviewer asks next
- *Newton or Fisher scoring?* Scoring replaces the Hessian by its expectation; it is more stable far from the
  optimum and converges linearly; Newton converges quadratically near it. Many implementations start with scoring.
- *Confidence interval for the shape?* Better on the log scale, \(\exp(\log\hat k \pm z\,\mathrm{se}/\hat k)\), or by profile
  likelihood, since the shape's sampling distribution is skewed in small samples.
- *Where does censoring show up in trading?* Time to fill for limit orders (cancelled orders are censored), time to
  default, holding periods of positions still open at the end of the sample, strategy lifetimes.
- *What if censoring depends on the outcome?* The likelihood above assumes non-informative censoring; if units are
  withdrawn because they look about to fail, the estimate is biased.
