### The idea
Minimising a quadratic subject to linear constraints is a linear problem: set the gradient of the Lagrangian
to zero and you get a linear system. The optimal weights are always a combination of \(\Sigma^{-1}\mathbf{1}\)
and \(\Sigma^{-1}\mu\), and the constraints only decide the coefficients.

### Derivation
**Minimum variance.** Minimise \(w^\top \Sigma w\) subject to \(\mathbf{1}^\top w = 1\). With the Lagrangian
\(w^\top \Sigma w - 2k(\mathbf{1}^\top w - 1)\), the gradient \(2\Sigma w - 2k\mathbf{1}\) vanishes when

$$\Sigma w = k\,\mathbf{1} \quad\Longrightarrow\quad w = \frac{\Sigma^{-1}\mathbf{1}}{\mathbf{1}^\top \Sigma^{-1} \mathbf{1}},
\qquad w^\top \Sigma w = \frac{1}{\mathbf{1}^\top \Sigma^{-1} \mathbf{1}} .$$

In words: every asset has the same covariance with the optimal portfolio. If one had less, shifting weight to
it would lower the variance. In code: solve \(\Sigma y = \mathbf{1}\) by Cholesky and divide \(y\) by its sum.

**Target return.** A second multiplier gives \(\Sigma w = k\mathbf{1} + g\mu\), so
\(w = k\,\Sigma^{-1}\mathbf{1} + g\,\Sigma^{-1}\mu\). Put \(a = \mathbf{1}^\top\Sigma^{-1}\mathbf{1}\),
\(b = \mathbf{1}^\top\Sigma^{-1}\mu\), \(c = \mu^\top\Sigma^{-1}\mu\). The two constraints read

$$\begin{pmatrix} a & b \\ b & c \end{pmatrix}\begin{pmatrix} k \\ g \end{pmatrix} = \begin{pmatrix} 1 \\ r \end{pmatrix}
\quad\Longrightarrow\quad k = \frac{c - br}{ac - b^2}, \qquad g = \frac{ar - b}{ac - b^2} .$$

By Cauchy-Schwarz \(ac - b^2 > 0\) unless \(\mu\) is a multiple of \(\mathbf{1}\). The variance along the frontier
is \((a r^2 - 2br + c)/(ac - b^2)\), a parabola in \(r\) with its minimum at \(r = b/a\).

**Tangency.** The ratio \(\mu^\top w/\sqrt{w^\top\Sigma w}\) does not change when \(w\) is scaled, and its
gradient vanishes when \(\Sigma w \propto \mu\): \(w = \Sigma^{-1}\mu / b\).

### Sanity checks
- Uncorrelated assets: \(w_i \propto 1/\sigma_i^2\). Two assets:
  \(w_1 = \dfrac{\sigma_2^2 - \rho\sigma_1\sigma_2}{\sigma_1^2 + \sigma_2^2 - 2\rho\sigma_1\sigma_2}\), which is
  negative for the riskier asset as soon as \(\rho\) exceeds the ratio of the smaller volatility to the larger.
- Equal variances and equal correlations: equal weights, by symmetry.
- Target \(r = b/a\) returns the minimum-variance portfolio (\(g = 0\)); target \(r = c/b\) returns the tangency
  portfolio (\(k = 0\)). Every frontier portfolio is a mix of those two.

### Why the raw answer is unusable
Write \(\Sigma = \sum_i \lambda_i q_i q_i^\top\). Then

$$\Sigma^{-1}\mathbf{1} = \sum_i \frac{q_i^\top \mathbf{1}}{\lambda_i}\,q_i :$$

each eigen-direction is weighted by **one over** its variance, so the weights are dominated by the smallest
eigenvalues. Those are exactly what a sample covariance matrix gets wrong: its spectrum is more spread out than
the truth, and its smallest eigenvalues are too small. The optimiser piles into directions that only look
riskless. With true covariance \(I\), 20 assets and 40 observations, the variance the optimiser *predicts* is
about half the true minimum and the variance it *realises* is about double: a factor of four between the
backtest and reality (roughly \(1 - n/T\) and \(1/(1 - n/T)\)). With fewer observations than assets the sample
matrix is singular and the problem has no answer at all.

The standard cure is shrinkage: use \((1 - \delta)S + \delta\,\bar\sigma^2 I\). The eigenvectors stay, each
eigenvalue moves to \((1 - \delta)\lambda_i + \delta\bar\sigma^2\), the small ones are lifted most in relative
terms, and the weights are pulled towards equal weights.

### Usual mistakes
- Inverse-variance weights when the assets are correlated.
- Forming \(\Sigma^{-1}\) (or solving the \((n + 2)\)-dimensional system) when two solves and a \(2 \times 2\)
  system do the job.
- Forgetting that weights may be negative, and "fixing" a short position by clipping it.
- Normalising \(\Sigma^{-1}\mu\) when its entries sum to a negative number: the result sums to 1 but has the
  *lowest* Sharpe ratio. The best portfolio is then net short.

### Follow-ups an interviewer asks next
- Add a long-only constraint? (No closed form: a quadratic programme. Some weights sit at zero and the rest
  solve the same equations on the remaining assets.)
- Maximise \(\mu^\top w - \tfrac{\gamma}{2} w^\top\Sigma w\) with no budget constraint?
  (\(w = \tfrac{1}{\gamma}\Sigma^{-1}\mu\): the tangency direction, scaled by risk aversion.)
- How sensitive is the answer to \(\mu\)? (Very. Errors in \(\mu\) are multiplied by \(\Sigma^{-1}\), again
  largest along small-eigenvalue directions. The minimum-variance portfolio at least avoids estimating \(\mu\).)
- What is the variance of the minimum-variance portfolio in the equicorrelation case?
  (\(\sigma^2\big(\rho + (1 - \rho)/n\big)\), which never falls below \(\rho\sigma^2\).)
