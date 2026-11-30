### The idea
The neutral portfolios form a linear subspace, the orthogonal complement of the exposure columns. The closest point
of a subspace to a vector is its orthogonal projection, which is exactly the residual of a least-squares regression
of the alpha on the exposures. Adding risk changes the geometry: the mean-variance problem measures distance in the
metric of \(D\), so the projection becomes a weighted regression.

### Derivation
- **Part 1.** Lagrangian \(\lVert h - \alpha\rVert^2 + 2\lambda^\top B^\top h\): \(h = \alpha - B\lambda\), and
  \(B^\top h = 0\) gives \(\lambda = (B^\top B)^{-1}B^\top\alpha\), the OLS coefficients. So
  \(h = (I - B(B^\top B)^{-1}B^\top)\alpha\), the OLS residual.
- **Follow-up.** \(\nabla: \alpha - Dh - B\lambda = 0\), so \(h = D^{-1}(\alpha - B\lambda)\); \(B^\top h = 0\) gives
  \(\lambda = (B^\top D^{-1}B)^{-1}B^\top D^{-1}\alpha\): the weighted least-squares coefficients with weights
  \(1/d_i\). Then \(h^* = D^{-1}r\), with \(r\) the WLS residual.
- Dividing the OLS residual by \(d_i\) is neutral only if all \(d_i\) are equal: \(B^\top D^{-1}r_{OLS} \ne 0\) in
  general.

### Sanity checks
- A single column of ones: neutralising is demeaning.
- An alpha that is itself a combination of exposures neutralises to zero; one orthogonal to them is unchanged.
- Neutralising twice is the same as once (a projection is idempotent).

### Usual mistakes
- Adding an intercept by habit: with a full set of sector dummies it is collinear, and without dummies it makes the
  answer dollar-neutral, which you may or may not want.
- Neutralising the alpha by OLS, then risk-weighting it, and believing the result is still neutral.
- Regressing the exposures on the alpha (the wrong direction).
- Inverting \(B^\top B\) explicitly when it is ill-conditioned; a QR decomposition of \(B\) is the stable route.

### Follow-ups an interviewer asks next
- *Why not just constrain the optimiser?* That is what the follow-up does; the regression view shows what the
  constraint does to the alpha (and what it removes from it).
- *How much alpha survives?* \(\lVert h\rVert^2/\lVert\alpha\rVert^2 = 1 - R^2\) of the regression; if most of the
  alpha's variance is explained by known factors, there was little new in it.
- *Neutral to a factor with a full covariance model?* Replace \(D\) by \(\Sigma\); the same Lagrangian gives
  \(h = \Sigma^{-1}(\alpha - B\lambda)\) with GLS weights.
