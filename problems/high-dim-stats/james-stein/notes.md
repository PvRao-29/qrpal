### The idea
Each \(x_i\) is the best you can do for \(\theta_i\) alone. Judged together, the vector \(x\) is too long: on
average \(\lVert x\rVert^2 = \lVert\theta\rVert^2 + p\sigma^2\), so the noise adds length in every one of the
\(p\) directions. Shrinking the whole vector by the right factor trades a little bias for a large cut in
variance, and the right factor can be estimated from \(\lVert x\rVert^2\) itself. With three or more
coordinates the estimate of that factor is good enough that the trade wins for every \(\theta\).

### Derivation
**Empirical Bayes.** Pretend \(\theta \sim N(0, \tau^2 I)\). The posterior mean is
\(\big(1 - \frac{\sigma^2}{\sigma^2 + \tau^2}\big)x\), but \(\tau^2\) is unknown. Marginally
\(x \sim N(0, (\sigma^2 + \tau^2)I)\), so \(\lVert x\rVert^2 = (\sigma^2 + \tau^2)\chi^2_p\) and, because
\(E[1/\chi^2_p] = 1/(p - 2)\),

$$E\Big[\frac{(p - 2)\sigma^2}{\lVert x\rVert^2}\Big] = \frac{\sigma^2}{\sigma^2 + \tau^2}.$$

Plug that unbiased estimate into the posterior mean and you have James–Stein.

**Stein's unbiased risk estimate.** For \(\hat\theta = x + g(x)\), integration by parts gives
\(E\lVert \hat\theta - \theta\rVert^2 = p\sigma^2 + E\big[\lVert g\rVert^2 + 2\sigma^2 \nabla\cdot g\big]\).
With \(g = -b\,x/\lVert x\rVert^2\): \(\lVert g\rVert^2 = b^2/\lVert x\rVert^2\) and
\(\nabla\cdot g = -b(p - 2)/\lVert x\rVert^2\), so

$$R(b) = p\sigma^2 - E\Big[\frac{2b(p - 2)\sigma^2 - b^2}{\lVert x\rVert^2}\Big],$$

minimised at \(b = (p - 2)\sigma^2\), where the saving is \((p-2)^2\sigma^4 E[1/\lVert x\rVert^2] > 0\). For
\(p \le 2\) the saving is zero or negative: the divergence of \(x/\lVert x\rVert^2\) is \((p-2)/\lVert x\rVert^2\).

**Positive part.** On \(\{\lVert x\rVert^2 < (p - 2)\sigma^2\}\) the plain estimate points away from \(x\).
Replacing it by 0 there lowers the loss pointwise in expectation, so \(\hat\theta_{JS+}\) beats
\(\hat\theta_{JS}\) everywhere (and is itself inadmissible, though only slightly).

**Grand mean.** Shrink \(x - \bar x 1\) instead of \(x\). It lives in a \((p-1)\)-dimensional subspace, so the
same argument with \(\chi^2_{p-1}\) gives the constant \((p - 1) - 2 = p - 3\).

### Sanity checks
- At \(\theta = 0\) the risk of James–Stein is exactly \(2\sigma^2\), whatever \(p\): from \(p\sigma^2\) to
  \(2\sigma^2\).
- As \(\lVert\theta\rVert \to \infty\), the factor tends to 1 and the risk to \(p\sigma^2\): no harm done.
- \(\lVert x\rVert^2 = 9\), \(p = 3\), \(\sigma^2 = 1\): factor \(8/9\). Doubling \(x\) and quadrupling
  \(\sigma^2\) doubles the estimate (scale equivariance).

### Usual mistakes
- Using \(p\) or \(p - 1\) instead of \(p - 2\) (or \(p - 2\) instead of \(p - 3\) towards the mean).
- Passing \(\sigma\) instead of \(\sigma^2\).
- Shrinking each coordinate by its own factor \(1 - \sigma^2/x_i^2\): that is not James–Stein and does not
  dominate.
- Thinking each coordinate improves. The **sum** of squared errors falls; a particular \(\theta_i\), an
  outlier, can be estimated worse.

### Follow-ups an interviewer asks next
- *Unknown \(\sigma^2\)?* Replace it by an independent estimate \(s^2\) with \(\nu\) degrees of freedom and use
  the constant \((p-2)\nu/(\nu + 2)\).
- *Different noise per coordinate?* No single factor is right; estimate the prior variance by maximum
  likelihood or moments and shrink each coordinate by \(\sigma_i^2/(\sigma_i^2 + \hat\tau^2)\).
- *Where does this show up in practice?* Shrinking estimated alphas, Sharpe ratios or betas towards a common
  value (Blume and Vasicek betas), and shrinking a covariance matrix towards a target (Ledoit–Wolf).
- *Is shrinking to zero special?* No. Any fixed target works and dominates \(x\); the gain is largest when the
  target is near \(\theta\).
