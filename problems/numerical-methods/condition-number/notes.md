### The idea
\(\kappa_2(A) = \sigma_{\max}/\sigma_{\min}\) is the ratio of the largest to the smallest stretch \(A\) applies to
a unit vector. A relative perturbation of \(b\) along the direction \(A\) shrinks most becomes, after inversion, a
relative perturbation of \(x\) up to \(\kappa\) times larger. The numerical difficulty is computing
\(\sigma_{\min}\) itself without destroying it.

### Derivation
**The bound.** \(\delta x = A^{-1}\delta b\), so \(\lVert\delta x\rVert \le \lVert A^{-1}\rVert\,\lVert\delta
b\rVert = \lVert\delta b\rVert/\sigma_{\min}\), and \(\lVert b\rVert \le \sigma_{\max}\lVert x\rVert\). Dividing,

$$\frac{\lVert\delta x\rVert/\lVert x\rVert}{\lVert\delta b\rVert/\lVert b\rVert} \le \frac{\sigma_{\max}}{\sigma_{\min}} = \kappa_2(A),$$

with equality when \(b\) is along the top left-singular vector and \(\delta b\) along the bottom one.

**Why not \(A^\top A\).** Its eigenvalues are \(\sigma_i^2\), and an eigenvalue solver in double precision gets
each one to within about \(u\,\sigma_{\max}^2\). For \(\sigma_{\min}^2\) that is a relative error of \(u\kappa^2\):
\(2 \times 10^{-16} \times 10^{16} = 2\) at \(\kappa = 10^8\). On \(A\) itself the error is \(u\,\sigma_{\max}\),
a relative \(u\kappa = 10^{-8}\) in \(\sigma_{\min}\).

**One-sided Jacobi.** Rotate pairs of columns \((a_p, a_q)\) by the angle that makes them orthogonal: with
\(\alpha = \lVert a_p\rVert^2\), \(\beta = \lVert a_q\rVert^2\), \(\gamma = a_p^\top a_q\),
\(\zeta = (\beta - \alpha)/2\gamma\) and \(t = \operatorname{sign}\zeta/(|\zeta| + \sqrt{1 + \zeta^2})\). Sweep
until every pair is orthogonal; the column norms are the singular values. (Alternatively, \(\kappa =
\lVert A\rVert_2\lVert A^{-1}\rVert_2\) for square \(A\), with each norm from power iteration.)

**Amplification.** Solve \(A\,\delta x = \delta b\) directly. Subtracting \(\text{solve}(b + \delta b) -
\text{solve}(b)\) cancels: with \(\lVert\delta b\rVert/\lVert b\rVert = 10^{-14}\), the difference has only a
couple of correct digits.

**Hilbert.** \(H\) is symmetric positive definite, so \(\kappa_2 = \lambda_{\max}(H)/\lambda_{\min}(H) =
\lambda_{\max}(H)\,\lambda_{\max}(H^{-1})\). \(H^{-1}\) has integer entries and is computed exactly with
fractions; power iteration gets the largest eigenvalue of each matrix to full relative precision. The rounded
floating-point Hilbert matrix is a different matrix: for \(n = 12\) its condition number (\(1.74 \times 10^{16}\))
differs from the exact one (\(1.71 \times 10^{16}\)) in the second digit.

### Sanity checks
- Orthogonal matrices have \(\kappa = 1\); scaling \(A\) does not change \(\kappa\).
- \(\kappa(H_n)\) grows like \(e^{3.5n}\): 19.3, 524, \(1.55 \times 10^4\), …, \(1.5 \times 10^{10}\) at
  \(n = 8\), \(1.7 \times 10^{16}\) at \(n = 12\).
- A polynomial regression on ten points in \([0, 1]\) with monomials up to degree 7 already has
  \(\kappa \approx 1.5 \times 10^{5}\);
  centring and scaling \(x\) or using orthogonal polynomials fixes most of it.

### Usual mistakes
- Eigenvalues of \(A^\top A\) for \(\sigma_{\min}\), or solving the normal equations for a regression with
  \(\kappa(X) = 10^6\): you then work with \(\kappa = 10^{12}\).
- The determinant as a measure of near-singularity: \(\det(10^{-3} I_{10}) = 10^{-30}\) but \(\kappa = 1\).
- Inverting \(A\) to solve a system, or to get \(\delta x\).
- Treating the floating-point Hilbert matrix as the Hilbert matrix.

### Follow-ups an interviewer asks next
- What does \(\kappa\) mean for OLS? (The sensitivity of \(\hat\beta\) to the data; with QR the error is about
  \(u\kappa(X)\) plus \(u\kappa(X)^2\) times the relative residual, through the normal equations always
  \(u\kappa(X)^2\).)
- A covariance matrix with \(\kappa = 10^{10}\) in a mean-variance optimiser? (The weights are driven by noise in
  the smallest eigenvalues; shrink the covariance or regularise.)
- How do you estimate \(\kappa\) cheaply for a large matrix? (From an LU factorisation with a condition estimator
  such as Hager's or Higham's 1-norm method, at \(O(n^2)\) extra cost.)
