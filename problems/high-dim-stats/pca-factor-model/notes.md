### The idea
A covariance matrix of \(N\) assets has \(N(N+1)/2\) numbers to estimate; a \(k\)-factor model has about
\(N(k + 1)\). PCA supplies the factors (the directions with the most variance), and a diagonal matrix absorbs
what is left, asset by asset. The structure "low rank plus diagonal" is also exactly what Woodbury inverts
cheaply: the hard part of \(F^{-1}\) is a \(k \times k\) problem.

### Derivation
**Uniqueness.** \(B = SP\), with \(P = \sum_{i\le k} q_iq_i^\top\) the projector onto the top-\(k\) eigenspace. When
\(\lambda_k > \lambda_{k+1}\) that space is determined by \(S\), and so is its projector, whatever orthonormal
basis you choose inside it (and whatever signs). So \(B\), \(D\) and \(F\) are functions of \(S\).

**Specific variances.** \(D_{jj} = S_{jj} - \sum_{i\le k}\lambda_i q_{ji}^2 = \sum_{i>k}\lambda_i q_{ji}^2 \ge 0\).
It is zero when asset \(j\) lies in the factor space; then \(F\) is singular.

**Woodbury.** With \(U = [q_1 \dots q_k]\) and \(C = \operatorname{diag}(\lambda_1..\lambda_k)\), check
\((D + UCU^\top)\big(D^{-1} - D^{-1}U M^{-1}U^\top D^{-1}\big) = I\) for \(M = C^{-1} + U^\top D^{-1}U\): expand and
use \(UCU^\top D^{-1}U M^{-1} = UC(M - C^{-1})M^{-1} = UC - UM^{-1}\). \(M\) is symmetric positive definite, so
factor it by Cholesky \(M = LL^\top\), set \(W = L^{-1}U^\top D^{-1}\), and \(F^{-1} = D^{-1} - W^\top W\).

**Determinant lemma.** \(\det(D + UCU^\top) = \det D\,\det(I + CU^\top D^{-1}U) = \det D\,\det C\,\det M\), so
\(\log\det F = \sum_j \log D_{jj} + \sum_{i\le k}\log\lambda_i + 2\sum_a \log L_{aa}\).

### Sanity checks
- Equicorrelation \(\rho\), one factor: \(F = dI + aJ\) with \(a = \lambda_1/N = (1 + (N-1)\rho)/N\) and
  \(d = 1 - a\). The model's correlation is \(a > \rho\) for \(N\) finite: the \(N - 1\) leftover eigenvalues
  \(1 - \rho\) are spread over the diagonal and the off-diagonal pays for it.
- \(k = 0\): \(F = \operatorname{diag}(S)\), the "no correlations" model. \(k = N - 1\): \(F\) differs from \(S\)
  only through the last component's off-diagonal part.
- \(\operatorname{diag} F = \operatorname{diag} S\) for every \(k\): the model reproduces each asset's variance.
- \(F\) is positive definite whenever every \(D_{jj} > 0\), even if \(S\) is singular (fewer days than assets):
  that is the point.

### Usual mistakes
- Using the eigen-decomposition of \(F\) (or of \(S\)) to invert: it is not low rank plus diagonal in that
  basis, and costs \(O(N^3)\).
- Taking \(D = \operatorname{diag}(S)\) instead of \(\operatorname{diag}(S - B)\), which double-counts the factor
  variance on the diagonal.
- Taking the bottom \(k\) components (an eigen-solver that sorts ascending).
- Inverting \(C^{-1} + U^\top D^{-1} U\) with a general solver that ignores its symmetry; fine at \(k = 3\),
  wasteful at \(k = 50\).
- Calling a tiny specific variance zero, or a zero one tiny: decide with a relative threshold.

### Follow-ups an interviewer asks next
- *How do you choose \(k\)?* Eigenvalues above the Marchenko–Pastur edge, a scree plot, or out-of-sample
  likelihood; with \(N/T\) large, few eigenvalues are distinguishable from noise.
- *PCA factors or fundamental factors?* PCA adapts to the data but its factors rotate and are hard to name;
  fundamental (industry, style) factors are interpretable and stable. Many risk models mix both.
- *Is PCA the maximum-likelihood factor model?* No. Maximum-likelihood factor analysis fits \(D\) and the
  loadings jointly (an EM iteration); PCA is the limit where specific variances are small and equal.
- *What does a minimum-variance optimiser do with a tiny specific variance?* It loads up on that asset hedged
  by the factors, betting on noise; floor the specific variances.
