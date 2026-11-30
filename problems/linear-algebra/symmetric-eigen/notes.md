### The idea
An orthogonal change of basis keeps the eigenvalues, and a rotation in one coordinate plane can be aimed to
kill one off-diagonal entry. Each such rotation moves weight from the off-diagonal part onto the diagonal, so
repeating it over all pairs drives the matrix to diagonal form. Nothing depends on the gaps between eigenvalues,
which is what makes power iteration fragile.

### Derivation
**One rotation.** Let \(J\) be the identity except \(J_{pp} = J_{qq} = c\), \(J_{pq} = s\), \(J_{qp} = -s\), with
\(c = \cos t\), \(s = \sin t\). Entry \((p, q)\) of \(J^\top A J\) is

$$(c^2 - s^2)\,a_{pq} + cs\,(a_{pp} - a_{qq}) ,$$

which is zero when \(\cot 2t = \theta = \dfrac{a_{qq} - a_{pp}}{2a_{pq}}\). With \(T = \tan t\) that is
\(T^2 + 2\theta T - 1 = 0\); take the smaller root:

$$T = \frac{\operatorname{sign}(\theta)}{|\theta| + \sqrt{\theta^2 + 1}}, \qquad c = \frac{1}{\sqrt{T^2 + 1}}, \qquad s = Tc .$$

**Why it converges.** \(J^\top A J\) has the same sum of squared entries as \(A\). Outside the \(2 \times 2\) block,
the entries of rows and columns \(p, q\) are only rotated into each other, so their squares are conserved. Hence
the off-diagonal sum of squares drops by exactly \(2a_{pq}^2\) per rotation. Sweep over all pairs until it is
below, say, \(10^{-30}\) of the total; a \(10 \times 10\) matrix takes five or six sweeps. Accumulating
\(V \leftarrow VJ\) gives orthonormal eigenvectors, \(A = V\Lambda V^\top\).

**Why the repair is unique.** Group equal eigenvalues: \(C = \sum_\mu \mu\,P_\mu\), where \(P_\mu = \sum q_i q_i^\top\)
over an orthonormal basis of the eigenspace of \(\mu\). Another orthonormal basis is \(\tilde Q = QU\) with \(U\)
orthogonal, and \(\tilde Q \tilde Q^\top = QUU^\top Q^\top = QQ^\top\): the projector does not care. So
\(B = \sum_\mu \max(\mu, f)\,P_\mu\) is a function of \(C\) alone. Better still, every clipped eigenvalue ends at
the same value \(f\), so

$$B = f\,I + \sum_{\lambda_i > f} (\lambda_i - f)\,q_i q_i^\top :$$

the clipped eigenvectors are never needed one by one. They act as a group, through the projector onto their span.

**Why the rescaling is safe.** \(B - C = \sum_{\lambda_i < f} (f - \lambda_i)\,q_i q_i^\top\) is positive
semidefinite, so \(B_{ii} \ge C_{ii} = 1\). And \(R = DBD\) with \(D\) diagonal stays positive semidefinite:
\(x^\top R x = (Dx)^\top B (Dx) \ge 0\).

### Sanity checks
- \(\sum_i \lambda_i = \operatorname{tr} A\) and \(\sum_i \lambda_i^2 = \sum_{i,j} a_{ij}^2\).
- Correlations \(0.9, 0.9, -0.9\) repair to \(0.5, 0.5, -0.5\): angles of 60, 60 and 120 degrees, three vectors
  squeezed flat into a plane. Three pairs at \(-0.8\) repair to \(-0.5 = -1/(n-1)\), the edge of what is possible.
- Rescaling shrinks things a little, so the smallest eigenvalue of \(R\) can end below the floor (0.081 for a
  floor of 0.1 in the second example). It is at least \(f / \max_i B_{ii}\).

### Where bad matrices come from, and what clipping does
A sample correlation matrix computed from one complete data set is always positive semidefinite. It stops
being so when the entries come from **different samples** (pairwise estimates with missing data, histories of
different lengths), when someone **overrides** an entry by hand, or when a stress test shocks a few correlations.
Each entry is a legal correlation; together they describe no possible world.

A negative eigenvalue \(\lambda\) with eigenvector \(q\) means the portfolio \(q\) has variance \(\lambda < 0\). A
minimum-variance optimiser will lever it without limit. After clipping, that portfolio has variance \(f\): still
the optimiser's favourite, with weight of order \(1/f\). So a positive floor is a cap on how hard you bet on
directions the data knows nothing about.

### Usual mistakes
- Power iteration with deflation: it never settles on \(\pm\lambda\) pairs and crawls on near-ties.
- A fixed number of sweeps, or sorting the eigenvalues without reordering the eigenvectors.
- Forgetting step 4, or dividing by \(B_{ii}\) instead of \(\sqrt{B_{ii}B_{jj}}\).
- Calling the result the *nearest* correlation matrix. It is not; and with \(f = 0\) it is still singular.

### Follow-ups an interviewer asks next
- Cost? (\(O(n^3)\) per sweep. For large \(n\), reduce to tridiagonal form first and run shifted QR.)
- A repair that needs no eigenvectors? (Shrink towards the identity: \((1 - \delta)C + \delta I\) has
  eigenvalues \((1 - \delta)\lambda + \delta\), so \(\delta = \frac{f - \lambda_{\min}}{1 - \lambda_{\min}}\)
  lifts the smallest to \(f\).)
- How would you get the truly nearest correlation matrix? (Alternate projections onto the positive
  semidefinite matrices and onto the unit-diagonal matrices, with Higham's correction.)
- Why is a complete-data sample correlation matrix never indefinite? (It is \(Z^\top Z/(T-1)\) for the
  standardised data \(Z\), a Gram matrix.)
