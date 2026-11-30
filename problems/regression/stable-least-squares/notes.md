### The idea
\((X^\top X)^{-1} X^\top y\) is the right mathematics and the wrong arithmetic. The singular values of
\(X^\top X\) are the squares of those of \(X\), so \(\kappa(X^\top X) = \kappa(X)^2\): the moment you form the Gram
matrix, half of your digits are gone. Orthogonal transformations do not stretch anything, so they do not
amplify rounding. Reduce \(X\) to a triangle with them and you only ever face \(\kappa(X)\).

### Derivation
**Why the Gram matrix fails.** For the intercept-plus-level example,

$$X^\top X = \begin{pmatrix} 4 & 4.000001 \\ 4.000001 & 4.0000020000005 \end{pmatrix}, \qquad \det = 8.4 \times 10^{-13}.$$

The determinant is the difference of two products near 16 that agree to 13 digits. A double holds 16, so
about 3 survive, and the solve returns \([2.983, 2.017]\) instead of \([3, 2]\).

**QR.** With \(X = QR\), \(Q^\top Q = I\) and \(R\) upper triangular,

$$\lVert y - Xb \rVert^2 = \lVert Q^\top y - Rb \rVert^2 + \lVert (I - QQ^\top) y \rVert^2 \quad\Longrightarrow\quad R\,\hat b = Q^\top y.$$

**Gram-Schmidt is regression.** \(q_k\) is the normalised residual of column \(k\) after regressing it on the
earlier columns, and \(r_{kk}\) is the length of that residual. The last row of \(R\hat b = Q^\top y\) says
\(\hat b_p = (\text{residual}_p^\top y)/(\text{residual}_p^\top \text{residual}_p)\): Frisch-Waugh. A tiny \(r_{kk}\) is a
column that the earlier ones almost reproduce.

**Which version.** Loss of orthogonality in \(Q\) is about \(\kappa^2\varepsilon\) for classical Gram-Schmidt
(all projections taken from the original column), \(\kappa\varepsilon\) for the modified version (projections
removed one at a time), and \(\varepsilon\) for Householder reflections \(H = I - 2vv^\top/v^\top v\) with
\(v = x - \alpha e_1\), \(\alpha = -\mathrm{sign}(x_1)\lVert x \rVert\). Modified Gram-Schmidt produces a good \(R\)
but an imperfect \(Q\), so \(Q^\top y\) formed afterwards is polluted. Carrying \(y\) through the same projections
as an extra column repairs that.

**Follow-up.** \(X^\top X = R^\top R\), so \((X^\top X)^{-1} = R^{-1} R^{-\top}\) and
\(\mathrm{tr}\big((X^\top X)^{-1}\big) = \lVert R^{-1} \rVert_F^2\). The same rows give standard errors:
\(\mathrm{se}_j = \hat\sigma \times\) (length of row \(j\) of \(R^{-1}\)).

### Sanity checks
- \(\kappa = 8.7 \times 10^6\), so \(\log_{10}\kappa \approx 6.9\). Normal equations: \(16 - 13.9 \approx 2\) digits
  (observed error 0.85%). QR: \(16 - 6.9 \approx 9\) digits (observed \(10^{-10}\)).
- The wrong coefficients still fit: their fitted values differ from the true ones by \(6 \times 10^{-9}\). The
  error lies along the direction \(X\) barely sees. A small residual never certifies the coefficients.
- Cubic in the raw year: \(\kappa = 5 \times 10^{16}\); with columns rescaled to unit length, \(6 \times 10^7\);
  with \(t\) centred and scaled to \([-1, 1]\) first, 7.5. The cheapest fix is a better basis.
- Orthonormal columns: \(\kappa = 1\), \(\kappa_F = p\).

### When it matters in practice
Powers and interactions of uncentred variables, a time index, price levels next to an intercept, two versions
of the same signal (5-day and 6-day momentum), dummy sets that nearly sum to one. Remedies, in order: centre
and scale; drop or merge near-duplicates; solve with QR or the SVD (what serious libraries do); ridge, which
replaces every \(\sigma_i^2\) by \(\sigma_i^2 + \lambda\).

Numerical and statistical trouble are one fact seen twice: \(\mathrm{Var}(\hat\beta) = \sigma^2 (X^\top X)^{-1}\) has
variance \(\sigma^2/\sigma_{\min}^2\) along the weakest direction, and \(\kappa_F^2\) is \(\lVert X \rVert_F^2\) times the
sum of the coefficient variances over \(\sigma^2\). With noisy \(y\), a stable solver returns exactly the
least-squares answer the data define, and that answer is still worthless along the weak direction.

### Usual mistakes
- Inverting \(X^\top X\) explicitly, or trusting Cholesky because the matrix is "positive definite".
- Classical Gram-Schmidt, or modified Gram-Schmidt followed by a separate \(Q^\top y\).
- Reporting \(\max|r_{ii}|/\min|r_{ii}|\) as the condition number. It is only a lower bound for \(\kappa\): too
  small by a factor of 2 to 20 on these designs, and \(650\) against \(1.5 \times 10^9\) on Kahan's
  \(30 \times 30\) example.
- Reading a huge \(\kappa\) as collinearity when it is only units (dollars next to basis points). Rescale first.

### Follow-ups an interviewer asks next
- Rank-deficient \(X\)? (QR with column pivoting, or the SVD and the minimum-norm solution \(X^{+} y\).)
- Leverages from the factorisation? (\(H = QQ^\top\), so \(h_{ii}\) is the squared length of row \(i\) of \(Q\).)
- Why does ridge fix the arithmetic too? (The system matrix has eigenvalues \(\sigma_i^2 + \lambda\), so its
  condition number is \((\sigma_{\max}^2 + \lambda)/(\sigma_{\min}^2 + \lambda)\).)
- A new row arrives: refit from scratch? (No. Update \(R\) with \(p\) plane rotations, \(O(p^2)\); that is
  recursive least squares done stably.)
