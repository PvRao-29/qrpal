### The idea
Write the probability of the data as a function of the parameter, take logs so the product becomes a sum,
and find the peak. For smooth likelihoods the peak is where the derivative is zero. The uniform case is there
to remind you that a maximum can also sit on a boundary.

### Derivation
**Bernoulli.** With \(k = \sum x_i\), \(\ell(p) = k\log p + (n - k)\log(1 - p)\). Then
\(\ell'(p) = k/p - (n - k)/(1 - p) = 0\) gives \(\hat p = k/n\).

**Exponential.** \(\ell(\lambda) = n\log\lambda - \lambda\sum x_i\), so \(\ell' = n/\lambda - \sum x_i = 0\) and
\(\hat\lambda = n/\sum x_i = 1/\bar x\).

**Normal.**

$$\ell(\mu, \sigma) = -\frac n2\log(2\pi) - n\log\sigma - \frac{1}{2\sigma^2}\sum (x_i - \mu)^2 .$$

\(\partial\ell/\partial\mu = 0\) gives \(\hat\mu = \bar x\). Then
\(\partial\ell/\partial\sigma = -n/\sigma + \sum (x_i - \bar x)^2/\sigma^3 = 0\) gives

$$\hat\sigma^2 = \frac1n\sum (x_i - \bar x)^2 .$$

**Uniform.** Every observation has density \(1/\theta\) provided \(\theta \ge x_i\), so \(L(\theta) = \theta^{-n}\)
for \(\theta \ge \max x_i\) and 0 otherwise. Where it is positive it is strictly decreasing, so
\(\hat\theta = \max x_i\). The derivative is never zero.

### Sanity checks
- **Bias of \(\hat\sigma^2\).** \(E[\hat\sigma^2] = \frac{n-1}{n}\sigma^2\), a bias of \(-\sigma^2/n\): 10% low
  with ten points. The \(n - 1\) sample variance is this estimate multiplied by \(n/(n-1)\).
- \(\hat\lambda = 1/\bar x\) is biased the other way: \(E[\hat\lambda] = \frac{n}{n-1}\lambda\).
- \(\max x_i\) can never exceed \(\theta\), and \(E[\max] = \frac{n}{n+1}\theta\).
- At the normal MLE the log-likelihood is \(-\frac n2\big(\log(2\pi\hat\sigma^2) + 1\big)\); for \([2, 4, 4, 6]\)
  that is \(-7.062\), against \(-7.448\) at \(\sigma = 2\).

### Usual mistakes
- Dividing by \(n - 1\) in \(\hat\sigma^2\). That is the unbiased estimate, not the maximum-likelihood one.
- Returning the mean \(\bar x\) for the exponential rate.
- Differentiating \(\theta^{-n}\), finding no root, and concluding there is no MLE; or answering
  \(2\bar x\), which is the method-of-moments estimate.
- Dropping \(-\frac n2\log 2\pi\) from a log-likelihood whose value is asked for, or passing a variance where
  a standard deviation is expected.

### Follow-ups an interviewer asks next
- *Is an MLE unbiased?* Not in general: \(\hat\lambda\), \(\hat\sigma^2\) and \(\max x_i\) above are all
  biased. It is consistent, and asymptotically
  normal with variance \(1/(n\,I(\theta))\), where \(I\) is the Fisher information; for a coin that is
  \(p(1-p)/n\).
- *MLE of the mean wait \(1/\lambda\)?* \(\bar x\). The MLE of a function of the parameter is that function
  of the MLE.
- *How does this relate to least squares?* With normal errors, maximising the likelihood over the mean
  parameters is minimising the sum of squares.
- *Poisson counts?* \(\hat\lambda = \bar x\), by the same two lines.
