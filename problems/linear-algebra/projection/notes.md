### The idea
The closest point of a subspace to \(y\) is the one where the error is perpendicular to the subspace. Writing
that perpendicularity down gives a small square linear system, the normal equations. Least squares *is* this
projection: the fitted values are the projection of \(y\) onto the columns of the design matrix.

### Derivation
Let \(p = A\beta\). The residual \(y - A\beta\) has to be orthogonal to every column of \(A\):

$$A^\top (y - A\beta) = 0 \quad\Longrightarrow\quad A^\top A\,\beta = A^\top y, \qquad
p = A (A^\top A)^{-1} A^\top y = Hy .$$

With independent columns \(A^\top A\) is symmetric positive definite, so solve the system by Cholesky (or
elimination) instead of inverting. For a single column \(a\): \(p = \dfrac{a^\top y}{a^\top a}\,a\).

Perpendicular means closest because, for any other point \(Az\) of the column space, Pythagoras gives
\(\lVert y - Az \rVert^2 = \lVert y - p \rVert^2 + \lVert p - Az \rVert^2\).

**Leverage.** \(H\) is symmetric and \(H^2 = H\). So \(h_{ii} = (H^2)_{ii} = \sum_j h_{ij}^2 \ge h_{ii}^2\),
which forces \(0 \le h_{ii} \le 1\). And
\(\operatorname{tr} H = \operatorname{tr}\big((A^\top A)^{-1} A^\top A\big) = n\). With \(A^\top A = LL^\top\),
\(h_{ii} = \lVert L^{-1} a_i \rVert^2\) for the \(i\)-th row \(a_i\).

### Sanity checks
- Projecting onto the all-ones column puts the mean of \(y\) in every slot; each leverage is \(1/m\).
- \(y\) already in the column space: \(p = y\), residual 0. Projecting twice changes nothing.
- Square invertible \(A\): the column space is everything, \(H = I\), every leverage is 1.
- Fitting a line: \(h_{ii} = \frac{1}{m} + \frac{(x_i - \bar x)^2}{\sum_j (x_j - \bar x)^2}\). Points far from
  \(\bar x\) pull the line hardest.

### Usual mistakes
- Forming \((A^\top A)^{-1}\) explicitly: slower and less accurate than solving.
- Computing the residual norm as \(\sqrt{\lVert y \rVert^2 - \lVert p \rVert^2}\): catastrophic cancellation
  when the fit is good.
- Forgetting that \(A^\top A\) squares the condition number; a QR factorisation of \(A\) is the stable route.
- Projecting onto the rows instead of the columns.

### Follow-ups an interviewer asks next
- What if the columns are dependent? (\(A^\top A\) is singular: \(\beta\) is not unique, but \(p\) still is.
  Drop redundant columns or use the pseudo-inverse.)
- What does \(I - H\) do? (It projects onto the orthogonal complement, i.e. it makes residuals.
  \(\operatorname{tr}(I - H) = m - n\) is the residual degrees of freedom.)
- How does leverage enter the residuals? (\(\operatorname{Var}(e_i) = \sigma^2 (1 - h_{ii})\), and the
  leave-one-out residual is \(e_i / (1 - h_{ii})\).)
- Eigenvalues of \(H\)? (1 with multiplicity \(n\), 0 with multiplicity \(m - n\).)
