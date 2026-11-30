### The idea
For a quadratic loss the gradient is linear in \(b\), so one step applies a fixed matrix to the error
\(b - b^\ast\). Convergence becomes a statement about that matrix's eigenvalues.

### Derivation
$$\nabla L(b) = \tfrac1n X^\top (Xb - y) = Hb - c, \qquad H = \tfrac1n X^\top X, \quad c = \tfrac1n X^\top y .$$

A minimiser satisfies \(Hb^\ast = c\), so subtracting \(b^\ast\) from both sides of the update gives

$$b_{k+1} - b^\ast = (I - \text{lr}\cdot H)\,(b_k - b^\ast).$$

\(H\) is symmetric positive semidefinite with eigenvalues \(\lambda_{\max} \ge \dots \ge \lambda_{\min} \ge 0\). Along
eigenvector \(i\) the error is multiplied by \(1 - \text{lr}\,\lambda_i\) each step. It dies out for every
\(\lambda_i > 0\) exactly when \(|1 - \text{lr}\,\lambda_i| < 1\), that is

$$0 < \text{lr} < \frac{2}{\lambda_{\max}}, \qquad
\rho(\text{lr}) = \max_i |1 - \text{lr}\,\lambda_i| = \max\big(|1 - \text{lr}\,\lambda_{\min}|,\; |1 - \text{lr}\,\lambda_{\max}|\big).$$

(Directions with \(\lambda_i = 0\) never move, and never change the loss.) The two terms balance at
\(\text{lr}^\ast = 2/(\lambda_{\min} + \lambda_{\max})\), where \(\rho^\ast = (\kappa - 1)/(\kappa + 1)\) with
condition number \(\kappa = \lambda_{\max}/\lambda_{\min}\).

**Beyond quadratics: the descent lemma.** If \(\nabla L\) is Lipschitz with constant \(M\) (here \(M = \lambda_{\max}\)),

$$L\big(b - \text{lr}\,\nabla L(b)\big) \le L(b) - \text{lr}\,\big(1 - \tfrac12 \text{lr}\, M\big)\,\lVert \nabla L(b) \rVert^2 .$$

The bracket is positive iff \(\text{lr} < 2/M\), so every step lowers the loss. The guaranteed drop is largest at
\(\text{lr} = 1/M\).

### Sanity checks
- A column of ones: \(H = 1\) and the error is multiplied by \(1 - \text{lr}\). One step suffices at
  \(\text{lr} = 1\); the sign flips for ever at 2; the error doubles each step at 3.
- \(H = \operatorname{diag}(2, 0.5)\): threshold 1, \(\kappa = 4\), best step 0.8 with \(\rho = 3/5\).
- For large \(\kappa\), \(\rho^\ast \approx 1 - 2/\kappa\): about \(1.15\,\kappa\) steps per decimal digit.

### Usual mistakes
- Dropping the \(1/n\), or using the eigenvalues of \(X^\top X\) instead of \(X^\top X / n\).
- Quoting \(1/\lambda_{\max}\) as the limit. That is the safest step, not the largest stable one.
- Updating coordinates one after another inside a step. That is coordinate descent.
- Assuming a tiny step is harmless: the rate is then \(1 - \text{lr}\,\lambda_{\min}\), barely below 1.

### Follow-ups an interviewer asks next
- Why rescale features first? (It pulls \(\kappa\) towards 1, and the rate is \((\kappa-1)/(\kappa+1)\).)
- What does momentum buy? (The rate improves to \((\sqrt\kappa - 1)/(\sqrt\kappa + 1)\): steps scale with \(\sqrt\kappa\), not \(\kappa\).)
- And Newton's method? (It multiplies the gradient by \(H^{-1}\), so a quadratic is solved in one step, at \(O(p^3)\) per step.)
- What changes with stochastic gradients? (A constant step only reaches a noise ball of radius proportional to
  the step, so the step must decay.)
