### The idea
The equations \(w_i(\Sigma w)_i = \tfrac1n w^\top\Sigma w\) look like a nasty nonlinear system, but they are
scale-free: any positive multiple of a solution solves them too. So drop the budget, look for \(y > 0\) with
\(y_i(\Sigma y)_i = b_i\) (a fixed right-hand side), and notice that this is \(\nabla f(y) = 0\) for

$$f(y) = \tfrac12 y^\top\Sigma y - \sum_i b_i \log y_i ,$$

which is strictly convex and blows up at the boundary. A strictly convex function has at most one stationary
point, and a minimum exists, so the solution exists and is unique; rescale it to sum to one.

### Derivation
Gradient \(\Sigma y - b/y\), Hessian \(\Sigma + \operatorname{diag}(b_i/y_i^2)\), positive definite everywhere.
Newton: solve \(H d = -\nabla f\), backtrack until \(y + td > 0\) and \(f\) decreases enough, then take full
steps once the decrement \(-\nabla f^\top d\) is small; convergence is quadratic. Coordinate descent works too:
with the others fixed, \(y_i\) solves \(\Sigma_{ii}y_i^2 + c_iy_i - b_i = 0\), \(c_i = \sum_{j\ne i}\Sigma_{ij}y_j\).
Finally \(w = y/\mathbf 1^\top y\) and \(w_i(\Sigma w)_i / w^\top\Sigma w = b_i/\sum_j b_j\).

Closed forms: with two assets the condition \(w_1(\Sigma w)_1 = w_2(\Sigma w)_2\) reduces to
\(w_1^2\sigma_1^2 = w_2^2\sigma_2^2\) (the cross terms are equal), so \(w \propto 1/\sigma\) for any correlation.
With a diagonal \(\Sigma\), \(w_i \propto \sqrt{b_i}/\sigma_i\). With a constant correlation, \(w \propto 1/\sigma\)
again: substituting \(w_i\sigma_i = k\) makes every contribution equal.

### Sanity checks
- Copies of an asset share its weight equally, so cloning an asset gives that risk source more weight in
  total (two copies together carry \(2/n\) of the risk): risk parity is not invariant to duplicates.
- The risk parity portfolio's volatility lies between that of the minimum-variance portfolio and that of equal
  weights (Maillard, Roncalli and Teiletche).
- Risk parity is the maximum-Sharpe portfolio when every asset has the same Sharpe ratio and all correlations
  are equal: then \(\Sigma^{-1}\mu \propto D^{-1}C^{-1}\mathbf 1 \propto 1/\sigma\), since \(\mathbf 1\) is an
  eigenvector of a constant-correlation matrix.

### Usual mistakes
- Equating weights times volatilities (\(w_i\sigma_i\) equal) and calling it risk parity: that is "naive" risk
  parity, correct only for two assets or a constant correlation.
- A multiplicative fixed-point update that oscillates or converges to a stationary point of the wrong problem.
- Running Newton on the original equations with the budget constraint, where the Jacobian can be singular and
  nothing keeps the iterate positive.
- Stopping on a line-search failure near the optimum: \(f\) has stopped changing in floating point long before
  the weights are accurate. Test the step or the gradient, not the decrease in \(f\).

### Follow-ups an interviewer asks next
- *Why do people lever risk parity?* It is low-volatility (heavy in the low-volatility assets). The argument is
  that if it has a higher Sharpe ratio than a capital-weighted mix, levering it to the same volatility earns
  more, provided leverage is cheap and available.
- *What if an asset has a negative correlation with everything?* Still a unique positive solution; the hedge
  gets a large weight because its contribution is small per unit.
- *Long-short risk parity?* Without \(w > 0\) the solution is no longer unique (there are up to \(2^n\) sign
  patterns), and the convex reformulation applies orthant by orthant.
- *How does it relate to the problems with costs?* Add a turnover penalty to \(f\) and you lose the closed-form
  structure but keep convexity.
