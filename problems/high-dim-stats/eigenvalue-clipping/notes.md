### The idea
Random-matrix theory tells you which eigenvalues of \(C\) could be pure noise: everything inside the
Marchenko–Pastur band. Inside the band the individual eigenvalues and eigenvectors are meaningless, so the
honest thing is to say "all these directions have the same variance" and give them the average. Outside it,
keep what you measured. Averaging (rather than, say, setting them to 1) keeps the total variance, the trace.

### Derivation
Let \(P = \sum_{\text{signal}} q_iq_i^\top\), the orthogonal projector onto the span of the signal eigenvectors.
Then

$$B = \sum_{\text{signal}} \lambda_i q_iq_i^\top + \bar\lambda\,(I - P) = CP + \bar\lambda (I - P), \qquad \bar\lambda = \frac{\operatorname{tr} C - \operatorname{tr} CP}{N - \operatorname{tr} P}.$$

The projector onto an eigenspace (or onto a union of whole eigenspaces) does not depend on how you pick the
eigenvectors, so \(B\) is unique; this is also why a repeated eigenvalue is harmless unless it straddles the
edge. \(\operatorname{tr} B = \operatorname{tr} CP + \bar\lambda(N - \operatorname{tr}P) = \operatorname{tr} C = N\).
But \(B_{ii} \ne 1\) in general, so rescale: \(R = D^{-1/2} B D^{-1/2}\) with \(D = \operatorname{diag}(B)\).
That is a congruence, so \(R\) stays positive semidefinite.

**Block example.** For a block of size \(k\) with correlation \(\rho\), the top eigenvalue
\(1 + (k-1)\rho\) has eigenvector \(\mathbf 1_k/\sqrt k\). If it is signal, the block of \(B\) is
\(\lambda_{\text{top}} J/k + \bar\lambda (I - J/k)\), whose off-diagonal over diagonal is
\(\frac{(\lambda_{\text{top}} - \bar\lambda)/k}{\lambda_{\text{top}}/k + \bar\lambda(1 - 1/k)}\). If it is noise,
the block becomes \(\bar\lambda I\) and its correlations vanish.

### Sanity checks
- Noise eigenvalues already equal (one-factor equicorrelation): nothing changes.
- Nothing above the edge: \(R = I\). With \(N = 4\), \(T = 10\) the edge is 2.66, so even an average
  correlation of 0.1 across four assets (top eigenvalue 1.3) is called noise.
- \(N > T\): \(C\) has \(N - T + 1\) zero eigenvalues (one degree of freedom goes to the mean); they are noise,
  and clipping lifts them to \(\bar\lambda > 0\), so \(R\) is invertible.
- The cleaned matrix is never "more correlated" in the noise directions: their variances are equalised.

### Usual mistakes
- Setting noise eigenvalues to 1, or to 0, which changes the trace (and with 0, leaves \(R\) singular).
- Forgetting the rescale, so the diagonal is not 1 and \(R\) is not a correlation matrix.
- Rebuilding \(B\) from eigenvectors of a sloppy solver: if the off-diagonal part is not driven to rounding
  level, the rebuilt matrix is visibly wrong at \(10^{-8}\).
- Using \(\sqrt{T/N}\), or the edge with \(\sigma^2 = \lambda_{\max}/N\) instead of \(1 - \lambda_{\max}/N\).

### Follow-ups an interviewer asks next
- *What does clipping do to a minimum-variance portfolio?* It raises the smallest eigenvalues, so the optimiser
  stops piling into directions that only look riskless; out-of-sample risk falls and the in-sample risk
  estimate becomes more honest.
- *Clipping or shrinkage?* Ledoit–Wolf moves every eigenvalue linearly towards the mean; clipping leaves the
  top ones alone and flattens the rest. Rotationally invariant estimators interpolate optimally.
- *Is the top eigenvector itself trustworthy?* Its overlap with the true one is below 1 when the eigenvalue is
  close to the edge; the market mode, far above it, is estimated well.
- *What about the lower edge?* Eigenvalues far below \((1 - \sqrt{N/T})^2\) cannot be noise either, but in
  practice they come from near-duplicate assets and are left in the noise bulk.
