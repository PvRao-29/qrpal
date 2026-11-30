### The idea
A quadratic loss decouples along the eigenvectors of its Hessian, so the whole question reduces to scalars: how
fast does the error along one direction of curvature \(\lambda\) die out? Gradient descent multiplies it by
\(1 - \text{lr}\,\lambda\), and one step size must serve both the steepest direction (\(L\)) and the flattest
(\(\mu\)). Momentum adds a second number to tune, and with it something remarkable becomes possible: a setting at
which **every** direction decays at the same rate.

### Derivation
Since \(v_k = b_k - b_{k-1}\), the update is \(b_{k+1} = b_k - \text{lr}\,\nabla f(b_k) + \beta\,(b_k - b_{k-1})\).
Subtract \(b^\ast\) and project on an eigenvector with eigenvalue \(\lambda\) (there, \(\nabla f = \lambda e\)):

$$e_{k+1} = (1 + \beta - \text{lr}\,\lambda)\, e_k - \beta\, e_{k-1} .$$

Solutions are combinations of \(z_1^k\) and \(z_2^k\), where \(z_{1,2}\) are the roots of

$$z^2 - (1 + \beta - \text{lr}\,\lambda)\, z + \beta = 0, \qquad z_1 z_2 = \beta ,$$

and the asymptotic rate is \(\rho = \max(|z_1|, |z_2|)\).

- **Complex roots** are conjugates, so \(|z_1| = |z_2| = \sqrt{\beta}\), whatever \(\lambda\) is. This happens when
  \((1 + \beta - \text{lr}\,\lambda)^2 \le 4\beta\), that is

$$(1 - \sqrt\beta)^2 \;\le\; \text{lr}\,\lambda \;\le\; (1 + \sqrt\beta)^2 .$$

- **Real, distinct roots** have product \(\beta\), so the larger one exceeds \(\sqrt\beta\).

So \(R(\text{lr}, \beta) \ge \sqrt\beta\), with equality exactly when the whole interval \([\mu, L]\) fits in the
band: \(\text{lr}\,\mu \ge (1 - \sqrt\beta)^2\) and \(\text{lr}\,L \le (1 + \sqrt\beta)^2\). A suitable lr exists iff
\((1 + \sqrt\beta)/(1 - \sqrt\beta) \ge \sqrt\kappa\). Take the smallest such \(\beta\), which makes both ends tight:

$$\sqrt{\beta^\ast} = \frac{\sqrt\kappa - 1}{\sqrt\kappa + 1}, \qquad
\text{lr}^\ast = \frac{(1 - \sqrt{\beta^\ast})^2}{\mu} = \frac{4}{(\sqrt L + \sqrt\mu)^2}, \qquad
R^\ast = \sqrt{\beta^\ast} .$$

**Nothing does better.** If both roots at some \(\lambda\) have modulus at most \(r < 1\), then \(\beta \le r^2\)
and \(|1 + \beta - \text{lr}\,\lambda| \le r + \beta/r\). At \(\lambda = \mu\) this gives
\(\text{lr}\,\mu \ge (1 - r)(1 - \beta/r)\), and at \(\lambda = L\) it gives \(\text{lr}\,L \le (1 + r)(1 + \beta/r)\).
Dividing, \(\kappa \le \big(\tfrac{1+r}{1-r}\big)^2\), so \(r \ge (\sqrt\kappa - 1)/(\sqrt\kappa + 1)\) for every setting.

**Gradient descent.** The worst factor \(\max(|1 - \text{lr}\,\mu|, |1 - \text{lr}\,L|)\) is smallest when the two are
equal: \(\text{lr} = 2/(\mu + L)\), rate \((\kappa - 1)/(\kappa + 1)\).

**Steps.** \(r^k = \varepsilon\) gives \(k = \ln \varepsilon / \ln r\). For large \(\kappa\),
\(\ln\frac{\kappa+1}{\kappa-1} \approx \frac{2}{\kappa}\) and \(\ln\frac{\sqrt\kappa+1}{\sqrt\kappa-1} \approx \frac{2}{\sqrt\kappa}\):

$$k_{\text{GD}} \approx \frac{\kappa}{2} \ln\frac1\varepsilon, \qquad k_{\text{HB}} \approx \frac{\sqrt\kappa}{2} \ln\frac1\varepsilon .$$

### Why \(\kappa\) is the enemy, and why momentum gets \(\sqrt\kappa\)
The step size is capped by the steepest direction (about \(1/L\)), so the flattest direction advances by a
fraction of about \(\mu/L = 1/\kappa\) of its error per step. Momentum treats the two kinds of direction
differently. Along a flat direction successive gradients agree, the velocity builds up, and the effective step
grows towards \(\text{lr}/(1 - \beta)\). Along a steep direction successive gradients alternate in sign and
cancel inside the velocity. One knob, two effects, and the balance point is \(\sqrt\kappa\).

### Sanity checks
- \(\kappa = 1\): \(\beta^\ast = 0\), \(\text{lr}^\ast = 1/L\), rate 0. One step is exact.
- \(\kappa = 4\): lr \(= 4/9\), \(\beta = 1/9\), rate \(1/3\) against \(3/5\) for gradient descent.
- \(\kappa = 100\), \(\varepsilon = 10^{-6}\): 691 steps against 69. At \(\kappa = 10^4\): 69,078 against 691.
- The customary \(\beta = 0.9\) is the optimal momentum for \(\kappa \approx 1{,}440\).
- Momentum also widens the stable range of step sizes, from \(\text{lr} < 2/L\) to \(\text{lr} < 2(1 + \beta)/L\).
- The count is asymptotic. At the optimum the two roots coincide for \(\lambda = \mu\) and \(\lambda = L\), so those
  errors decay like \((A + Bk)\,\rho^k\), a little slower than \(\rho^k\). A run on a four-eigenvalue problem with
  \(\kappa = 100\) needed 91 steps rather than 69 (gradient descent: 674); with \(\kappa = 10^4\), 1,038 against
  67,345.

### Standardising features reduces \(\kappa\)
For least squares the Hessian is \(X^\top X / n\), so \(\kappa\) mixes two things: the **scales** of the columns
and their **correlations**. Two uncorrelated features with standard deviations 1 and 100 give \(\kappa = 10^4\);
standardised, \(\kappa = 1\). Scaling cannot remove correlation: two standardised features with correlation
\(r\) have \(\kappa = (1 + r)/(1 - r)\), which is 19 at \(r = 0.9\) and 199 at \(r = 0.99\). A ridge penalty helps
there, since it adds \(\lambda\) to every eigenvalue: \(\kappa\) becomes \((L + \lambda)/(\mu + \lambda)\).

### Usual mistakes
- Moving \(b\) with the old velocity and updating \(v\) afterwards, or taking the gradient at a look-ahead point
  (that is Nesterov's method, a different iteration).
- Using the averaging form \(v \leftarrow \beta v + (1 - \beta) g\) with the same lr: the step is then
  \((1 - \beta)\) times smaller.
- Returning \(\sqrt\beta\) for \(\beta\), or \(\beta\) for the rate.
- Keeping gradient descent's \(2/(\mu + L)\) as the step size. The optimal heavy-ball step is larger, between
  \(1/L\) and \(4/L\).

### Follow-ups an interviewer asks next
- Does this carry over to non-quadratic losses? (Not automatically. With these parameters heavy ball can fail to
  converge on some strongly convex functions. Nesterov's variant keeps a \(\sqrt\kappa\) guarantee for all
  smooth strongly convex losses.)
- What if \(\mu\) and \(L\) are unknown? (They usually are. Then \(\beta\) is a tuning parameter, and methods
  such as conjugate gradient reach the same \(\sqrt\kappa\) rate on quadratics without knowing either.)
- Why not Newton's method? (It removes \(\kappa\) altogether by rescaling with \(H^{-1}\), at \(O(p^3)\) per step.
  For a few dozen features, solve the normal equations directly and skip the iteration.)
- What does momentum do with noisy gradients? (It averages them over roughly \(1/(1 - \beta)\) steps, which
  smooths the path but amplifies the effective step, so the learning rate must come down with it.)
