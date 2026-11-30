### The idea
Three facts settle most "what are the eigenvalues?" questions. The eigenvalues sum to the trace and multiply to
the determinant. A matrix of rank \(r\) has \(n - r\) zero eigenvalues. And a function of a matrix keeps the
eigenvectors and applies the function to the eigenvalues (shift, scale, invert).

### Derivation
**2x2.** \(\lambda_1 + \lambda_2 = a + d\) and \(\lambda_1 \lambda_2 = ad - b^2\), so

$$\lambda = \frac{a + d}{2} \pm \sqrt{\Big(\frac{a - d}{2}\Big)^2 + b^2} .$$

**Rank one.** \((vv^\top)v = (v^\top v)\,v\), and \((vv^\top)x = 0\) on the \(n - 1\) dimensions orthogonal to
\(v\). Eigenvalues: \(\lVert v \rVert^2, 0, \dots, 0\).

**Equicorrelation.** \(C = (1 - \rho)I + \rho\,\mathbf{1}\mathbf{1}^\top\). The rank-one part has eigenvalues
\(n\rho, 0, \dots, 0\), and the identity part adds \(1 - \rho\) to each:

$$1 + (n - 1)\rho \ \ (\text{eigenvector } \mathbf{1}), \qquad 1 - \rho \ \ (n - 1 \text{ times}) .$$

\(C\) is a valid correlation matrix iff both are non-negative: \(-\tfrac{1}{n-1} \le \rho \le 1\).

**Inverse and shift.** \(Ax = \lambda x\) gives \(A^{-1}x = \lambda^{-1}x\), hence
\((A^{-1} + cI)x = (\lambda^{-1} + c)\,x\).

### Sanity checks
- Each list sums to the trace: \(a + d\), \(\sum v_i^2\), and \(n\) for a correlation matrix.
- The bound \(-1/(n-1)\) also drops out of \(\operatorname{Var}(\sum X_i) = n + n(n-1)\rho \ge 0\). Three
  variables cannot all be pairwise correlated below \(-0.5\).
- With \(\rho = 0.5\) and \(n = 100\) the top eigenvalue is 50.5: one "market" direction carries half of all
  the variance. An equal-weight portfolio has variance \(\lambda_1/n = \rho + (1 - \rho)/n\), which never
  diversifies below \(\rho\).

### Usual mistakes
- Not sorting. For \(\rho < 0\) the single eigenvalue \(1 + (n-1)\rho\) is the smallest one, and for a diagonal
  2x2 the larger entry may come second.
- Saying \(vv^\top\) has eigenvalue \(\lVert v \rVert\) (it is \(\lVert v \rVert^2\)), or forgetting the
  \(n - 1\) zeros.
- Reversing the list for \(A^{-1}\). That only works when all eigenvalues share a sign: \(2, -1\) become
  \(0.5, -1\).

### Follow-ups an interviewer asks next
- Eigenvectors of \(vv^\top\)? (\(v\) itself, and any basis of the hyperplane orthogonal to \(v\) for the
  eigenvalue 0.)
- Eigenvalues of \(A^2\), \(e^A\), \(A + cI\)? (\(\lambda^2\), \(e^\lambda\), \(\lambda + c\).)
- Condition number of the equicorrelation matrix for \(\rho > 0\)? (\(\frac{1 + (n-1)\rho}{1 - \rho}\), which
  grows linearly in \(n\).)
- Minimum-variance weights when all variances are equal and all correlations are \(\rho\)? (Equal weights, by
  symmetry.)
