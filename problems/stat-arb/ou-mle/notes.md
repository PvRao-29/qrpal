### The idea
The OU process is linear with Gaussian noise, so its transition over \(\Delta t\) is exactly normal and the sampled
path is a Gaussian AR(1). Maximum likelihood for an AR(1) conditional on the first value is least squares for the
coefficients and "RSS over \(m\)" for the variance. The OU parameters are a one-to-one reparametrisation, and the
MLE is invariant under reparametrisation: transform the AR(1) estimates.

### Derivation
- Transition: \(X_t = \mu + (X_{t-1} - \mu)\phi + \eta_t\), \(\phi = e^{-\kappa\Delta t}\),
  \(\eta_t \sim N\big(0, v\big)\), \(v = \sigma^2\int_0^{\Delta t}e^{-2\kappa s}ds = \sigma^2(1 - \phi^2)/(2\kappa)\).
- Log-likelihood: \(\ell = -\tfrac m2\log(2\pi v) - \tfrac{1}{2v}\sum_t (x_t - c - \phi x_{t-1})^2\) with
  \(c = \mu(1 - \phi)\), \(m = n - 1\). For any \(v\), \((c, \phi)\) maximise it by minimising the sum of squares: OLS.
  Then \(\partial\ell/\partial v = 0\) gives \(\hat v = \mathrm{RSS}/m\).
- Back out: \(\hat\kappa = -\ln\hat\phi/\Delta t\), \(\hat\mu = \hat c/(1 - \hat\phi)\),
  \(\hat\sigma^2 = 2\hat\kappa\hat v/(1 - \hat\phi^2)\). This needs \(0 < \hat\phi < 1\): otherwise the supremum is at the
  edge of the parameter space and there is no maximiser.
- Known \(\mu\): regress \(x_t - \mu\) on \(x_{t-1} - \mu\) without an intercept.

### Sanity checks
- Example: \(\hat v = 0.5/3 = 1/6\), \(\hat\sigma^2 = 2\ln 2 \cdot \tfrac16 / \tfrac34 = \tfrac49\ln 2\).
- At the MLE the residual term of \(\ell\) is exactly \(-m/2\), so \(\ell_{\max} = -\tfrac m2(\log(2\pi\hat v) + 1)\).
- Euler reads \(\kappa \approx (1 - \hat\phi)/\Delta t\) and \(\sigma^2 \approx \hat v/\Delta t\). At \(\kappa\Delta t = 2\),
  \(\phi = 0.135\): Euler gives \(\kappa \approx 0.86/\Delta t\) instead of 2, an error of more than half.

### Usual mistakes
- Using the Euler density (mean \(x + \kappa(\mu - x)\Delta t\), variance \(\sigma^2\Delta t\)) and calling it the MLE.
- Dividing RSS by \(m - 2\): that is the unbiased residual variance, not the likelihood maximiser.
- Forgetting the \(2\pi\) or the \(\tfrac12\) in the log-likelihood, which matters when you compare models by
  likelihood or AIC.
- Ignoring the small-sample bias: \(\hat\phi\) is biased toward 0, so \(\hat\kappa\) is biased up (mean reversion looks
  faster than it is), badly so when \(\kappa\) times the sample length is only a few.

### Follow-ups an interviewer asks next
- *What is the standard error of \(\hat\kappa\)?* From the AR(1): \(\mathrm{Var}(\hat\phi) \approx (1 - \phi^2)/m\), and by
  the delta method \(\mathrm{se}(\hat\kappa) \approx \mathrm{se}(\hat\phi)/(\phi\Delta t)\). With \(\phi\) near 1 it is huge.
- *Exact likelihood including \(x_0\)?* Add the stationary density \(N(\mu, \sigma^2/(2\kappa))\) for \(x_0\); the estimates
  then need a numerical optimiser, and differ only slightly for long paths.
- *Uneven sampling?* The same transition with \(\Delta t_i\) per step; no longer OLS, but the likelihood is still
  explicit.
