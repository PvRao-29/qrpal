### The idea
Draw where the event happens, then reweight. Shifting the normal to \(N(\theta, 1)\) makes the tail ordinary; the
weight \(e^{-\theta X + \theta^2/2}\) undoes the change of measure exactly. The estimator is unbiased for every
\(\theta\), but its variance depends strongly on \(\theta\): too small and the tail is still rare, too large and the
few draws near \(c\) carry enormous weights.

### Derivation
**Unbiased.** \(E_\theta[\mathbf 1\{X > c\} \varphi(X)/\varphi(X - \theta)] = \int_c^\infty \varphi(x)\,dx = p\).

**Second moment.** Completing the square,

$$E_\theta\big[\mathbf 1\{X > c\}\,w(X)^2\big] = \int_c^\infty \frac{\varphi(x)^2}{\varphi(x - \theta)}\,dx
= e^{\theta^2} \int_c^\infty \varphi(x + \theta)\,dx = e^{\theta^2}\,Q(c + \theta),$$

where \(Q(x) = P(Z > x) = \tfrac12 \operatorname{erfc}(x/\sqrt2)\). So the relative variance per draw is

$$r(\theta) = \frac{e^{\theta^2} Q(c + \theta)}{Q(c)^2} - 1.$$

At \(\theta = 0\) this is \((1 - p)/p\), plain Monte Carlo. Compute it as `expm1` of a sum of logs: \(e^{\theta^2}\)
alone overflows for \(\theta > 26.6\).

**Best shift.** Minimise \(\theta^2 + \ln Q(c + \theta)\): the derivative is \(2\theta - \lambda(c + \theta)\), with
\(\lambda(x) = \varphi(x)/Q(x)\) the inverse Mills ratio. Since \(x < \lambda(x) < x + 1/x\), the root sits just
above \(c\): \(\theta^\* \approx c + 1/(2c)\) for large \(c\). \(\lambda' \in (0, 1)\), so \(2\theta - \lambda\) is
increasing and bisection on \([0, c + 2]\) finds the unique root to full precision.

### Sanity checks
- \(c = 3\): \(r = 740\) unshifted, 3.39 at \(\theta = 3\), 3.33 at \(\theta^\* = 3.155\). The rule of thumb "shift to
  the threshold" is within 2% of optimal.
- \(c = 8\): \(r \approx 1.6 \times 10^{15}\) unshifted against 9.3 shifted, a gain of \(10^{14}\).
- At the optimum \(r\) grows only like \(c\): the relative error of a tail estimate stays bounded as the tail
  becomes rarer (logarithmic efficiency).
- \(c = 3\), \(\theta = 6\): \(r \approx 266\), nearly 80 times worse than at \(\theta = 3\); shift further and it
  overtakes plain Monte Carlo.

### Usual mistakes
- Forgetting the weight, or using \(e^{+\theta X}\): the estimate is then off by orders of magnitude.
- Computing \(p\) as \(1 - \Phi(c)\) for the relative variance; or computing \(e^{\theta^2}\) and \(Q\) separately.
- Minimising the variance by golden section and reporting 12 digits of \(\theta^\*\).
- Believing importance sampling always helps. A bad proposal can give infinite variance (heavier-tailed target
  than proposal).

### Follow-ups an interviewer asks next
- Multivariate tail, \(P(a^\top Z > c)\)? (Shift along \(a\) to the nearest point of the region, \(c\,a/\lVert
  a\rVert^2\): the dominating point.)
- Portfolio credit losses? (Twist the default probabilities conditional on the common factor, and shift the
  factor itself towards the bad scenarios.)
- How do you know the variance is finite? (Check \(E_q[(f\,p/q)^2] < \infty\); for normal shifts it always is, for
  a narrower proposal it may not be.)
