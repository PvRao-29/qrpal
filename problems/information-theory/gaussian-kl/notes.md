### The idea
\(\ln p(x) - \ln q(x)\) for two normals is a quadratic in \(x\), so its expectation under \(p\) needs only
\(E_p[X]\) and \(E_p[X^2]\). The answer splits into a **mean part** (the squared distance between the means in
units of \(q\)'s standard deviation) and a **spread part** that depends only on the ratio of the variances.

### Derivation
$$\ln\frac{p(x)}{q(x)} = \ln\frac{\sigma_2}{\sigma_1} - \frac{(x - \mu_1)^2}{2\sigma_1^2} + \frac{(x - \mu_2)^2}{2\sigma_2^2}.$$
Under \(p\): \(E[(X - \mu_1)^2] = \sigma_1^2\) and \(E[(X - \mu_2)^2] = \sigma_1^2 + (\mu_1 - \mu_2)^2\). So

$$D(p\,\|\,q) = \ln\frac{\sigma_2}{\sigma_1} + \frac{\sigma_1^2 + (\mu_1 - \mu_2)^2}{2\sigma_2^2} - \frac12
= \frac12\big(t - 1 - \ln t\big) + \frac{(\mu_1 - \mu_2)^2}{2\sigma_2^2}, \qquad t = \frac{\sigma_1^2}{\sigma_2^2}.$$

\(t - 1 - \ln t \ge 0\) with equality only at \(t = 1\), which shows \(D \ge 0\) and \(D = 0\) iff the
distributions are equal.

**Independent coordinates.** Both log densities are sums over coordinates, so \(D\) is the sum of the univariate
divergences.

**Full covariance.** The same argument with \(E_p[(X - a)^\top A (X - a)] = \operatorname{tr}(A\Sigma_1) + (\mu_1 - a)^\top A(\mu_1 - a)\):
$$D = \tfrac12\Big[\operatorname{tr}(\Sigma_2^{-1}\Sigma_1) + (\mu_2 - \mu_1)^\top\Sigma_2^{-1}(\mu_2 - \mu_1) - d + \ln\frac{\det\Sigma_2}{\det\Sigma_1}\Big].$$
Compute it with Cholesky factors: \(\operatorname{tr}(\Sigma_2^{-1}\Sigma_1) = \|L_2^{-1}L_1\|_F^2\), \(\ln\det\Sigma = 2\sum_i \ln L_{ii}\), and the
Mahalanobis term by a triangular solve. Never invert \(\Sigma_2\) explicitly.

**Numerics.** For \(t\) near 1, \(t - 1 - \ln t \approx (t-1)^2/2\): form \(u = t - 1 = (\sigma_1 - \sigma_2)(\sigma_1 + \sigma_2)/\sigma_2^2\) and
use the series \(u^2/2 - u^3/3 + \dots\) for small \(|u|\).

### Sanity checks
- Equal variances: \(D = \tfrac12 z^2\) with \(z = (\mu_1 - \mu_2)/\sigma\), symmetric in the two arguments.
- Equal means, \(\sigma_1 = \sigma_2/2\): \(D = \ln 2 - 3/8 = 0.318\); swapped, \(1.5 - \ln 2 = 0.807\). A \(q\) that is too
  narrow costs more than one that is too wide.
- \(\sigma_1 \to 0\) with \(\sigma_2\) fixed: \(D \approx \ln(\sigma_2/\sigma_1) \to \infty\) slowly.
- Correlated \(p\) against independent \(q\) with the same marginals: the means and variances cancel and \(D\)
  depends on the correlation matrix alone. Keep that in mind for the mutual-information problem.

### Usual mistakes
- Dividing the mean shift by \(\sigma_1\) instead of \(\sigma_2\): the expectation is under \(p\), but the penalty is
  measured by \(q\)'s density.
- Mixing standard deviations and variances (a factor 2 inside the log).
- Using \(\ln(\sigma_1/\sigma_2)\) for \(\ln(\sigma_2/\sigma_1)\): the result can then be negative, which is impossible.
- Treating KL as a distance: it is asymmetric and fails the triangle inequality.

### Follow-ups an interviewer asks next
- *How many observations to tell \(N(\mu, \sigma^2)\) from \(N(0, \sigma^2)\)?* The log-likelihood ratio grows by
  \(D = \tfrac12(\mu/\sigma)^2\) per observation, so about \(1/D\) times a few: for a daily Sharpe ratio of
  0.1, \(D = 0.005\) nats per day and hundreds of days per nat.
- *Which direction does variational inference minimise, and what does it do?* \(D(q\,\|\,p)\): mode-seeking, it
  underestimates spread; maximum likelihood minimises \(D(p_{\text{data}}\,\|\,q)\), which is mass-covering.
- *Is there a symmetric version?* \(D(p\,\|\,q) + D(q\,\|\,p)\) (Jeffreys), or the Jensen-Shannon divergence, which is
  bounded by \(\ln 2\).
