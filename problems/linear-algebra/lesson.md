## Why this matters
Almost everything a quant researcher computes is linear algebra with a statistical label. A regression is a
projection. A portfolio's variance is a quadratic form. PCA is the eigen-decomposition of a covariance matrix,
and "is this risk model valid?" asks whether a matrix is positive semidefinite. If you can see the geometry
behind those words, you can tell when a fit is unidentified, when a covariance matrix cannot be trusted, and why
an optimiser returned nonsense.

## From zero

**Vectors, dot product, norm, angle.** A vector is a list of \(n\) numbers. The dot product
\(u \cdot v = \sum_i u_i v_i\) measures how much two vectors point the same way:
\(u \cdot v = \lVert u \rVert \lVert v \rVert \cos\theta\), where \(\lVert u \rVert = \sqrt{u \cdot u}\) is the
length. A zero dot product means perpendicular (orthogonal): \((1, 2) \cdot (-2, 1) = 0\). A portfolio's return
is \(w \cdot r\), and the correlation of two return series is the cosine of the angle between them once each has
had its mean removed.

**A matrix is a linear map.** An \(m \times n\) matrix \(A\) sends \(x \in \mathbb{R}^n\) to \(Ax \in \mathbb{R}^m\).
Read the product by columns:

$$Ax = x_1 a_1 + x_2 a_2 + \dots + x_n a_n ,$$

a combination of the columns \(a_j\) with the entries of \(x\) as weights. Fitted values \(X\beta\) are a
combination of the feature columns. The product \(AB\) means "apply \(B\), then \(A\)"; its \((i, j)\) entry is
row \(i\) of \(A\) dotted with column \(j\) of \(B\). Order matters: \(AB \ne BA\) in general, and
\((AB)^\top = B^\top A^\top\).

**Column space, null space, rank.** The **column space** is everything \(Ax\) can produce. The **null space**
is every \(x\) with \(Ax = 0\). The **rank** is the number of independent columns (it equals the number of
independent rows), and rank plus the dimension of the null space is \(n\). In
\(\begin{pmatrix} 1 & 2 \\ 2 & 4 \end{pmatrix}\) the second column is twice the first: the rank is 1 and
\((2, -1)\) spans the null space. Two collinear features put a regression in exactly this situation.

**Solving \(Ax = b\).** A solution exists iff \(b\) is in the column space. It is unique iff the null space is
\(\{0\}\); otherwise adding a null vector to a solution gives another. For a square matrix these all say the
same thing: full rank, invertible, null space \(\{0\}\), non-zero determinant, no zero eigenvalue. You solve by
elimination: subtract multiples of rows until the system is triangular, then substitute back.

**Determinant.** The signed volume of the box spanned by the rows. It is zero exactly when the box is flat,
that is, when the columns are dependent. Also \(\det(AB) = \det A \det B\).

**Orthogonality and projection.** The closest point to \(y\) on the line through \(a\) is

$$p = \frac{a \cdot y}{a \cdot a}\,a ,$$

and what is left, \(y - p\), is perpendicular to \(a\). The same holds for a subspace: the closest point of the
column space of \(X\) to \(y\) is the one whose error is perpendicular to every column. That point is the
least-squares fit. **Regression is a projection**, and the residuals are the perpendicular part. A matrix \(Q\)
with orthonormal columns (\(Q^\top Q = I\)) preserves lengths and angles, which makes it the best basis to
compute in.

**Eigenvalues and eigenvectors.** A non-zero \(v\) is an eigenvector of a square \(A\), with eigenvalue
\(\lambda\), if \(Av = \lambda v\): the map only stretches \(v\). The eigenvalues add up to the trace (the sum of
the diagonal) and multiply to the determinant. \(\begin{pmatrix} 2 & 1 \\ 1 & 2 \end{pmatrix}\) has eigenvectors
\((1, 1)\) and \((1, -1)\) with eigenvalues 3 and 1; indeed \(3 + 1 = 4\) and \(3 \times 1 = 3\).

**Symmetric matrices are special.** If \(A = A^\top\), every eigenvalue is real and the eigenvectors can be
chosen orthonormal. Stack them as the columns of \(Q\):

$$A = Q \Lambda Q^\top = \sum_i \lambda_i\, q_i q_i^\top .$$

In the basis \(Q\) the matrix is diagonal: it stretches each \(q_i\) by \(\lambda_i\) and does nothing else. PCA
is this decomposition applied to a covariance matrix: the \(q_i\) are uncorrelated directions and the
\(\lambda_i\) are their variances.

**Positive semidefinite (PSD).** A symmetric \(A\) is PSD if \(x^\top A x \ge 0\) for every \(x\), and positive
definite if the inequality is strict for \(x \ne 0\). In the eigenbasis
\(x^\top A x = \sum_i \lambda_i (q_i \cdot x)^2\), so PSD means every eigenvalue is \(\ge 0\). **Every covariance
matrix is PSD**, because \(w^\top \Sigma w\) is the variance of the portfolio \(w\), and a variance cannot be
negative.

**Gradient of a quadratic.** The gradient collects the partial derivatives. For a linear function,
\(\nabla (b^\top x) = b\). For a quadratic form with **symmetric** \(A\), \(\nabla (x^\top A x) = 2Ax\), the
analogue of \((ax^2)' = 2ax\). Check with \(f = 2x_1^2 + 2x_1x_2 + 3x_2^2\), whose matrix is
\(\begin{pmatrix} 2 & 1 \\ 1 & 3 \end{pmatrix}\): \(\partial f/\partial x_1 = 4x_1 + 2x_2\). Setting a gradient to
zero is how least squares, ridge regression and mean-variance weights are derived. When \(A\) is not symmetric,
redo the differentiation rather than quoting the formula.

## The moves
1. **Read \(Ax\) as a combination of columns.** Ask "is \(b\) in the column space?" before computing anything.
2. **Turn "how many solutions" into rank**, and "is it invertible" into whichever equivalent is easiest.
3. **To minimise a distance, use perpendicularity**: the error is orthogonal to the subspace you fit from.
4. **For a symmetric matrix, change to its eigenbasis.** Quadratic forms, inverses and powers then act on each
   eigenvalue separately.
5. **Check eigenvalues with the trace and the determinant**, and any formula on a \(2 \times 2\) or diagonal case.
6. **To test a covariance matrix, look at its eigenvalues.**
7. **Never invert to solve.** Factor the matrix (elimination, Cholesky, QR) and solve triangular systems.

## Worked example
Two assets have volatilities 2% and 1% and correlation 0.5, so in units of percent squared
\(\Sigma = \begin{pmatrix} 4 & 1 \\ 1 & 1 \end{pmatrix}\). Take the equal-weight portfolio \(w = (0.5, 0.5)\).

- \(\Sigma w = (2.5, 1)\): the covariance of each asset with the portfolio. Asset 1 carries most of the risk.
- The portfolio variance is the quadratic form \(w^\top \Sigma w = w \cdot (\Sigma w) = 1.25 + 0.5 = 1.75\), a
  volatility of 1.32%.
- Is \(\Sigma\) valid? Trace 5, determinant 3, so the eigenvalues solve \(\lambda^2 - 5\lambda + 3 = 0\):
  \(\lambda = 4.30\) and \(0.70\). Both are positive, so \(\Sigma\) is positive definite.
- The top eigenvector is proportional to \((1, 0.30)\) and carries \(4.30/5 = 86\%\) of the total variance: the
  first principal component is mostly asset 1.
- Hedging asset 1 with \(h\) units of asset 2 leaves variance \(4 - 2h + h^2\), smallest at \(h = 1\), where it
  is 3. That \(h\) is the projection coefficient \(\operatorname{cov}/\operatorname{var} = 1/1\), and the
  variance falls by the fraction \(\rho^2 = 25\%\).

## Common traps
- Treating matrices like numbers: \(AB \ne BA\), and \((AB)^{-1} = B^{-1}A^{-1}\) with the order reversed.
- Reading a small determinant as "nearly singular". \(0.1\,I\) in 50 dimensions has determinant \(10^{-50}\)
  and is perfectly well behaved.
- Quoting \(2Ax\) for a matrix that is not symmetric.
- Expecting the symmetric-matrix facts from any matrix. In general eigenvalues can be complex and eigenvectors
  need not be perpendicular.
- Trusting a sample covariance matrix of \(n\) assets estimated from \(n\) or fewer observations: it is
  singular, so some portfolio appears to have zero risk.
- Comparing a floating-point pivot or eigenvalue with exactly zero. Use a tolerance.

## Reading plan
1. Kolter & Do, §1 and §2 (notation; vector-vector, matrix-vector and matrix-matrix products). Read §2.2 twice:
   the column picture of \(Ax\) carries everything else.
2. Kolter & Do, §3.1 to §3.7 (transpose, symmetric matrices, trace, norms, independence and rank, the inverse).
3. Kolter & Do, §3.8 to §3.10 (orthogonal matrices; range, nullspace and projection; the determinant).
4. Kolter & Do, §3.11 to §3.13 (quadratic forms and positive semidefinite matrices; eigenvalues; the symmetric
   case).
5. Kolter & Do, §4.1 to §4.4 and §4.6 (gradients, least squares, eigenvalues as optimisation).
6. Zhou, ch. 3.6 (Linear Algebra): Vectors; QR decomposition; Determinant, eigenvalue and eigenvector; Positive
   semidefinite/definite matrix; LU decomposition and Cholesky decomposition.
7. MIT Quant Bible, §4.2 and §4.3 (the hat matrix, ridge regression, principal components).
8. Max Dama on Automated Trading, §6.2 (why estimated covariance matrices need care).

Then work the problems in order, and run this topic's drills until the level-3 cards stop surprising you.
