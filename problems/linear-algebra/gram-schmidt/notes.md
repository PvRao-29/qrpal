### The idea
Take a vector and subtract its projections onto directions you already have: what is left is perpendicular to
all of them. Do this one column at a time, normalising as you go, and you have an orthonormal basis. The
coefficients you subtracted, written in a table, form an upper-triangular matrix.

### Derivation
For \(j = 1, \dots, n\), with \(a_j\) the \(j\)-th column of \(A\):

$$r_{ij} = q_i \cdot a_j \ \ (i < j), \qquad v_j = a_j - \sum_{i<j} r_{ij}\,q_i, \qquad
r_{jj} = \lVert v_j \rVert, \qquad q_j = \frac{v_j}{r_{jj}} .$$

Rearranged, \(a_j = \sum_{i \le j} r_{ij}\,q_i\): column \(j\) of \(A\) is a combination of the first \(j\) columns
of \(Q\). That statement, for every \(j\), is \(A = QR\) with \(R\) upper triangular. If \(v_j = 0\), then \(a_j\)
lies in the span of the earlier columns and the columns are dependent.

**Uniqueness.** \(A^\top A = R^\top Q^\top Q R = R^\top R\), so \(R^\top\) is the Cholesky factor of \(A^\top A\),
which is unique once its diagonal is positive. Then \(Q = AR^{-1}\) is forced.

**Why it matters for regression.** With \(A = QR\) the normal equations \(A^\top A\beta = A^\top y\) reduce to

$$R\beta = Q^\top y,$$

one back substitution, and the fitted values are \(QQ^\top y\). Nothing is squared, so the error grows with the
condition number \(\kappa(A)\) instead of \(\kappa(A)^2\).

### Sanity checks
- \(Q^\top Q = I_n\) always, but \(QQ^\top \ne I_m\) when \(m > n\): it is the projection onto the column space.
- Square \(A\): \(|\det A| = \prod_j r_{jj}\), base times height times height. Since \(r_{jj} \le \lVert a_j \rVert\),
  the volume is at most the product of the column lengths.
- Columns \((1,1,1)\) and \((0,1,2)\): \(Q\) holds the constant and the centred trend \((-1,0,1)/\sqrt2\). The
  squared row lengths of \(Q\) are \(5/6, 1/3, 5/6\), the leverages of the three points.

### Usual mistakes
- Computing every coefficient from the original \(a_j\) (classical Gram-Schmidt). Same answer in exact
  arithmetic, but with nearly dependent columns the \(q\)'s drift away from orthogonal. Subtract from the
  running remainder (modified Gram-Schmidt) or use Householder reflections.
- Using Householder and forgetting to flip signs so that the diagonal of \(R\) is positive.
- Dividing by a zero length when a column is dependent.
- Assuming the order of the columns is irrelevant. Only the span of the first \(j\) columns is preserved.

### Follow-ups an interviewer asks next
- Solve least squares with it? (\(R\beta = Q^\top y\) by back substitution.)
- Why is that better than the normal equations? (\(\kappa(A^\top A) = \kappa(A)^2\): forming \(A^\top A\) throws
  away half your digits.)
- What is the last coefficient of the regression in these terms? (\(\beta_n = q_n \cdot y / r_{nn}\): regress
  \(y\) on the part of the last regressor that the others cannot explain.)
- What happens to \(Q\) and \(R\) if you append a column to \(A\)? (The existing columns are unchanged; one
  new column is added to each.)
