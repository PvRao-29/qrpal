### The idea
The first principal component is the unit direction \(x\) that maximises the variance \(x^\top \Sigma x\) of the
projected data. That maximum is the largest eigenvalue, attained at its eigenvector. Multiplying a vector by
\(\Sigma\) again and again stretches it most along that direction, which gives an algorithm that needs nothing
but matrix-vector products.

### Derivation
**Why an eigenvector.** Maximise \(x^\top A x\) subject to \(x^\top x = 1\). The Lagrangian
\(x^\top A x - \lambda (x^\top x - 1)\) has gradient \(2Ax - 2\lambda x\), so every stationary point satisfies
\(Ax = \lambda x\), and the objective there equals \(\lambda\). The best of them is \(\lambda_1\).

**Power iteration.** Expand the starting vector in the orthonormal eigenbasis, \(x_0 = \sum_i c_i q_i\):

$$A^k x_0 = \lambda_1^k \Big( c_1 q_1 + \sum_{i \ge 2} c_i \big(\tfrac{\lambda_i}{\lambda_1}\big)^k q_i \Big) .$$

Normalising at each step, \(x_k \to \pm q_1\) with error of order \((\lambda_2/\lambda_1)^k\), provided
\(c_1 \ne 0\). The Rayleigh quotient \(x_k^\top A x_k\) estimates \(\lambda_1\) with error of order
\((\lambda_2/\lambda_1)^{2k}\), because it is stationary at \(q_1\).

**Explained variance.** \(\operatorname{tr} A = \sum_i \lambda_i\) is the total variance, so the first component
carries the share \(\lambda_1 / \operatorname{tr} A\).

### Sanity checks
- Diagonal \(A\): the largest diagonal entry, along a coordinate axis.
- Equicorrelation: \(\lambda_1 = 1 + (n-1)\rho\), share \(\rho + (1 - \rho)/n\), eigenvector
  \(\mathbf{1}/\sqrt{n}\).
- Rank one: share 1. Identity: share \(1/n\), the "no structure" baseline.
- With \(\lambda_2/\lambda_1 = 0.9\), twelve digits in the vector take about
  \(12 / \log_{10}(1/0.9) \approx 260\) iterations.

### Usual mistakes
- Starting from \((1, \dots, 1)\) or \(e_1\). If the start is orthogonal to \(q_1\) then \(c_1 = 0\) and the
  iteration converges to a different eigenvector. Use a random start.
- A small fixed number of iterations, or stopping when the eigenvalue estimate settles: it settles long before
  the vector does.
- Forgetting to normalise (overflow), or to fix the sign at the end.
- Dividing by a zero norm on the zero matrix.

### Follow-ups an interviewer asks next
- The second component? (Deflate: run the same iteration on \(A - \lambda_1 q_1 q_1^\top\).)
- What if \(\lambda_1 = \lambda_2\)? (The eigenvalue still converges, but the vector is just some unit vector
  in the top eigenspace: the direction is not unique.)
- PCA on the covariance or the correlation matrix? (Correlation when the units differ; otherwise the
  highest-variance variable dominates the first component.)
- How does this relate to the SVD of the demeaned data \(X\)? (\(\Sigma = X^\top X/(T - 1)\): the right singular
  vectors are the components and \(\lambda_i = s_i^2/(T - 1)\).)
