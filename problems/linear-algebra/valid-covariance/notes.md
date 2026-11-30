### The idea
A matrix is a covariance matrix iff it is symmetric and \(x^\top \Sigma x = \operatorname{Var}(x^\top X) \ge 0\)
for every \(x\). Positive *definite* matrices have a Cholesky factor, and attempting the factorisation is the
cheapest test for them. Semidefinite ones need a test that tolerates zero pivots.

### Derivation
**Cholesky.** Match the entries of \(A = LL^\top\) one column at a time:

$$L_{jj} = \sqrt{A_{jj} - \sum_{k<j} L_{jk}^2}, \qquad
L_{ij} = \frac{A_{ij} - \sum_{k<j} L_{ik} L_{jk}}{L_{jj}} \quad (i > j) .$$

\(A\) is positive definite iff every number under a square root is positive.

**Semidefinite.** Eliminate symmetrically, pivoting on the largest remaining diagonal entry. A negative
diagonal entry \(s_{ii}\) means \(e_i^\top S e_i < 0\). If the largest diagonal entry is zero, the rest of the
block must be zero too, because a PSD matrix has \(s_{ij}^2 \le s_{ii} s_{jj}\). Equivalent tests: all
eigenvalues \(\ge 0\), or *all* principal minors \(\ge 0\).

**Third correlation.** Standardised variables behave like unit vectors, with correlation as the cosine of the
angle between them. With \(\theta_1 = \arccos a\) and \(\theta_2 = \arccos b\), the angle between \(X\) and \(Z\)
is at least \(|\theta_1 - \theta_2|\), and its cosine is at least \(\cos(\theta_1 + \theta_2)\):

$$ab - \sqrt{(1 - a^2)(1 - b^2)} \ \le\ \operatorname{corr}(X, Z) \ \le\ ab + \sqrt{(1 - a^2)(1 - b^2)} .$$

The same interval solves \(\det = 1 + 2abc - a^2 - b^2 - c^2 \ge 0\) for \(c\).

### Sanity checks
- \(a = 0.9\), \(b = 0.8\): \(0.72 \pm \sqrt{0.19 \times 0.36}\), about \([0.4585, 0.9815]\). Two high
  correlations force the third to be positive.
- \(a = b = 0\): anything in \([-1, 1]\). \(a = 1\): \(X\) is \(Y\), so the answer is exactly \(b\).
- Every Gram matrix \(BB^\top\) is PSD, since \(x^\top BB^\top x = \lVert B^\top x \rVert^2\). A sample
  covariance from \(T\) observations of \(n > T - 1\) assets has rank at most \(T - 1\): PSD but singular.

### Usual mistakes
- Using plain Cholesky as the PSD test: it rejects \(\begin{pmatrix} 1 & 1 \\ 1 & 1 \end{pmatrix}\).
- Checking only the *leading* principal minors. That is Sylvester's criterion for definiteness;
  \(\begin{pmatrix} 0 & 0 \\ 0 & -1 \end{pmatrix}\) has leading minors 0 and 0 and is not PSD.
- Checking only that the entries lie in \([-1, 1]\), or only that \(\det \ge 0\).

### Follow-ups an interviewer asks next
- How do you draw correlated normals? (\(x = Lz\) with \(z\) i.i.d. standard normal, since
  \(\operatorname{Cov}(Lz) = LL^\top\). For two assets: \(x_2 = \rho z_1 + \sqrt{1 - \rho^2}\,z_2\).)
- Your estimated correlation matrix is not PSD. How do you repair it? (Clip negative eigenvalues at zero and
  rescale the diagonal back to 1, or shrink towards the identity.)
- How can an estimate fail to be PSD in the first place? (Pairwise estimates from different samples, or
  entries edited by hand.)
- Is correlation transitive? (No: \(a = b = 0.7\) still allows \(\operatorname{corr}(X, Z) = -0.02\).)
