### The idea
Maximising entropy subject to linear constraints always gives an exponential family: the log of the answer is
linear in the constrained statistics. With only a mean to match, \(p_k \propto e^{\lambda k}\), a geometric
distribution truncated at \(n\), and the single unknown \(\lambda\) is pinned down by the mean. Minimum relative
entropy to a prior is the same with the prior as the base measure: \(p_j \propto \text{prior}_j\, e^{\lambda x_j}\), an
**exponential tilt**.

### Derivation
Lagrangian: \(-\sum p_k\ln p_k - \alpha(\sum p_k - 1) - \lambda'(\sum k p_k - m)\). Setting the derivative in \(p_k\) to 0:
\(-\ln p_k - 1 - \alpha - \lambda' k = 0\), so \(p_k = e^{\lambda k}/Z(\lambda)\) with \(\lambda = -\lambda'\) and
\(Z = \sum_{k=0}^n e^{\lambda k}\). The entropy is strictly concave and the constraints linear, so this stationary point
is the unique maximum.

The mean \(M(\lambda) = \frac{d}{d\lambda}\ln Z\) has derivative \(\frac{d^2}{d\lambda^2}\ln Z = \operatorname{Var}_\lambda(K) > 0\): strictly
increasing from 0 (as \(\lambda \to -\infty\)) to \(n\) (as \(\lambda \to \infty\)), with \(M(0) = n/2\). One root; bisection on
\(\lambda\) is safe. Two points: the constraints alone fix \(p\). For \(n = 2\), \(r = e^\lambda\) solves a quadratic.

**Tilting.** The same Lagrangian with \(\ln(p_j/\text{prior}_j)\) gives \(p_j \propto \text{prior}_j e^{\lambda x_j}\), and the tilted
mean again increases in \(\lambda\). At an end of the range the limit \(\lambda \to \pm\infty\) leaves only the extreme scenarios.

**Numerics.** Subtract the largest exponent before exponentiating. Near the bottom end, compute the mean as
\(\sum_k k\,p_k\) (a sum of positive terms, accurate even at \(10^{-6}\)); near the top end, compute \(n - M\) as
\(\sum_k (n - k)p_k\) and compare it with \(n - m\), or use the symmetry \(p_k(m) = p_{n-k}(n - m)\).

### Sanity checks
- \(m = n/2\): uniform. \(m\) near 0: \(p_1 \approx m\), \(p_k \approx m^k\).
- \(n \to \infty\) with \(m\) fixed: the geometric distribution with mean \(m\), \(p_k = \frac{1}{1+m}\big(\frac{m}{1+m}\big)^k\); on
  \([0, \infty)\) with a density, the exponential distribution.
- Tilting a symmetric set of returns toward a higher mean shifts weight smoothly, multiplying each scenario by
  \(e^{\lambda x}\): it fattens the right tail and thins the left, rather than shifting every return by a constant.

### Usual mistakes
- Assuming the answer is binomial or Poisson: those have more structure than the mean alone.
- Solving \(M(\lambda) = m\) with Newton's method from \(\lambda = 0\) without a bracket: for \(m\) near an end it can jump
  far and overflow.
- Computing \(e^{\lambda k}\) directly for \(\lambda k\) in the hundreds.
- In the tilt, renormalising the prior on the extreme scenarios by count instead of by prior weight.

### Follow-ups an interviewer asks next
- *Mean and variance on the real line?* \(\ln p\) quadratic: the normal distribution, which is why it is the
  maximum-entropy choice for given variance.
- *Why use relative entropy for views?* Sanov's theorem: if scenarios are drawn from the prior, the empirical
  weights conditional on their average coming out at \(m\) concentrate on the tilted weights as the sample grows.
  The tilt is the most likely way for the view to come true.
- *Several views at once (a mean and a variance, or views on two assets)?* One multiplier per constraint; the dual
  is a smooth convex problem in a few variables, solved by Newton's method.
