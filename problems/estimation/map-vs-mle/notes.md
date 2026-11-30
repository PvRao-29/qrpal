### The idea
With a prior, the most probable parameter value given the data maximises likelihood times prior. For a normal
mean with known variance and a normal prior, both are Gaussian in \(\mu\), so the log posterior is a quadratic
and its peak is a weighted average of what the data say (\(\bar x\)) and what the prior says (\(m_0\)), each
weighted by its **precision** (inverse variance). The MLE is the special case of a prior with no precision.

### Derivation
Log posterior, up to a constant: \(-\frac{1}{2\sigma^2}\sum_i (x_i - \mu)^2 - \frac{1}{2\tau^2}(\mu - m_0)^2\).
Its derivative is \(\frac{n(\bar x - \mu)}{\sigma^2} - \frac{\mu - m_0}{\tau^2}\), which vanishes at

$$\hat\mu_{\text{MAP}} = w\,\bar x + (1 - w)\,m_0, \qquad w = \frac{n/\sigma^2}{n/\sigma^2 + 1/\tau^2} = \frac{n\tau^2}{n\tau^2 + \sigma^2}.$$

**Risk.** For a fixed true \(\mu\), \(\bar x \sim N(\mu, \sigma^2/n)\), so the MAP has bias \((1-w)(m_0 - \mu)\),
variance \(w^2\sigma^2/n\) and MSE their sum. Compared with the MLE's \(\sigma^2/n\), it wins exactly when
\((\mu - m_0)^2 < 2\tau^2 + \sigma^2/n\): when the prior is not too far from the truth.

**Laplace prior.** The log prior \(-|\mu - m_0|/b\) has a kink. The subgradient condition
\(n(\bar x - \mu)/\sigma^2 \in \operatorname{sign}(\mu - m_0)/b\) gives soft thresholding: with \(d = \bar x - m_0\) and
\(\lambda = \sigma^2/(nb)\), \(\hat\mu = m_0 + \operatorname{sign}(d)\max(|d| - \lambda, 0)\). Small effects are set exactly
to the prior centre; large ones are shrunk by a constant.

### Sanity checks
- \(\tau^2 \to \infty\): \(w \to 1\), the MLE. \(\tau^2 \to 0\) or \(n = 0\): the prior mean.
- \(n\tau^2 = \sigma^2\) (the prior is worth one observation): \(w = n/(n+1)\), as if \(m_0\) were one extra data point.
- The MAP always lies between \(m_0\) and \(\bar x\). For a normal posterior it is also the posterior mean and
  median; for the Laplace prior the posterior mean is never exactly \(m_0\), only the mode is.

### Usual mistakes
- Weighting by variances instead of precisions (giving the noisier source more weight).
- Forgetting that \(\bar x\) has variance \(\sigma^2/n\), not \(\sigma^2\): the data's weight grows with \(n\).
- Treating the Laplace case like the normal one and getting a linear shrink; or not returning \(m_0\) exactly
  inside the threshold.
- Calling a shrunk estimate "unbiased". It is biased towards \(m_0\) whenever \(\mu \ne m_0\); that bias is the price
  of the lower variance.

### Follow-ups an interviewer asks next
- *Which penalised regressions are MAP estimates?* Ridge is a normal prior on the coefficients, the lasso a Laplace
  prior; the penalty weight is \(\sigma^2/\tau^2\) (or \(\sigma^2/b\)).
- *Is the MAP invariant to reparameterisation?* No: the mode of a density changes under a non-linear change of
  variable. The MLE is invariant.
- *What if \(\sigma^2\) is unknown too?* Use a normal-inverse-gamma prior; the marginal posterior of \(\mu\) is a
  Student t.
- *How does this relate to James-Stein?* Shrinking many means towards their common average beats the separate
  MLEs in total MSE in three or more dimensions, whatever the true means are.
